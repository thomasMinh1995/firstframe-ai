"""One local image process; model downloads and setup are explicit operator tasks."""
import io
import logging
import os
import re
import signal
import subprocess
import tempfile
from contextlib import contextmanager, suppress
from pathlib import Path
from uuid import UUID

from app.runtime import load_dotenv
from PIL import Image

from app.api.schemas.projects import SceneOutline, Screenplay
from app.api.schemas.scenes import Scene
from app.api.schemas.screenplays import ScriptScene
from app.application.ai_provider import (
    MissingProviderConfigurationError,
    ProviderRequestError,
    ProviderTimeoutError,
)
from app.application.review_opposition import contains, normalized
from app.application.screenplay_composition import cast_names, sentences as action_sentences

ROOT = Path(__file__).resolve().parents[2] / ".data"
MODEL = "filipstrand/Z-Image-Turbo-mflux-4bit"
SKETCH_PROMPT_VERSION = "scene-sketch-direct-v5"
SCREENPLAY_SKETCH_PROMPT_VERSION = "screenplay-sketch-direct-v2"
PARAMETERS = {"width": 768, "height": 432, "steps": 9, "seed": 42, "quantize": 4,
              "low_ram": True, "mlx_cache_limit_gb": 2, "timeout_seconds": 180,
              "model_revision": "b3a8f31115a11f2f9e2fa0bfbc8d78dcc3e6568b", "mflux_version": "0.23.0", "mlx_version": "0.32.4"}
MAX_BYTES = 8 * 1024 * 1024


def validate_png(data: bytes) -> bytes:
    if not data or len(data) > MAX_BYTES:
        raise ProviderRequestError("Sketch exceeds byte limit")
    try:
        with Image.open(io.BytesIO(data), formats=("PNG",)) as image:
            if image.format != "PNG" or image.size != (768, 432) or getattr(image, "n_frames", 1) != 1:
                raise ValueError("Wrong sketch format or dimensions")
            image.verify()
        # Re-encode to remove metadata and ensure the pixels decode, not just the header.
        with Image.open(io.BytesIO(data), formats=("PNG",)) as image:
            clean = io.BytesIO()
            image.convert("RGB").save(clean, format="PNG")
        return clean.getvalue()
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        raise ProviderRequestError("Invalid PNG sketch") from error


class SceneImageStore:
    def __init__(self, root: Path):
        self.root = root

    def path(self, project_id: str, asset_id: str) -> Path:
        # These components never come from a model URL or filesystem path.
        return self.root / str(UUID(project_id)) / (str(UUID(asset_id)) + ".png")

    def save(self, project_id: str, asset_id: str, data: bytes) -> None:
        path = self.path(project_id, asset_id)
        data = validate_png(data)
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
            temporary.write(data)
            temporary_path = Path(temporary.name)
        temporary_path.replace(path)

    def pending(self, project_id: str, request_id: str, asset_id: str) -> Path:
        return self.path(project_id, asset_id).with_suffix(f".{UUID(request_id)}.part")

    def cleanup_pending(self, project_id: str, request_id: str, asset_id: str) -> None:
        self.pending(project_id, request_id, asset_id).unlink(missing_ok=True)

    @contextmanager
    def stage(self, project_id, request_id, asset_id, data, referenced):
        """Validate and write outside SQLite. Only link a new, unique asset inside the winning transaction."""
        data = validate_png(data)
        temp = self.pending(project_id, request_id, asset_id)
        target = self.path(project_id, asset_id)
        temp.parent.mkdir(parents=True, exist_ok=True)
        handle = open(temp, "xb", opener=lambda path, flags: os.open(path, flags, 0o600))
        linked = False

        def publish():
            nonlocal linked
            target.hardlink_to(temp)
            linked = True

        try:
            with handle:
                handle.write(data)
            yield publish
        except Exception:
            # Compensate only our own link if the SQLite commit rolled back.
            if linked and target.samefile(temp) and not referenced(asset_id):
                target.unlink()
            raise
        finally:
            for attempt in range(2):
                try:
                    self.cleanup_pending(project_id, request_id, asset_id)
                    break
                except OSError:
                    if attempt:
                        logging.getLogger(__name__).warning("Pending sketch cleanup needs retry: %s", temp)
                        if not linked:  # Never acknowledge cancellation before the temporary file is gone.
                            raise

    def read(self, project_id: str, asset_id: str) -> bytes:
        path = self.path(project_id, asset_id)
        if path.is_symlink() or path.stat().st_size > MAX_BYTES:
            raise ProviderRequestError("Invalid stored image")
        return validate_png(path.read_bytes())


class MfluxSceneProvider:
    model = MODEL
    parameters = PARAMETERS

    def __init__(self, root: Path = ROOT):
        self.root = root

    def command(self, prompt_path: Path, output: Path) -> list[str]:
        snapshot = self.root / "image-models/hub/models--filipstrand--Z-Image-Turbo-mflux-4bit/snapshots" / PARAMETERS["model_revision"]
        return [str(self.root / "image-runtime/bin/python"), "-m", "mflux.models.z_image.cli.z_image_turbo_generate",
                "--model", str(snapshot), "--base-model", "z-image-turbo", "--quantize", "4", "--width", "768", "--height", "432",
                "--steps", "9", "--seed", "42", "--low-ram", "--mlx-cache-limit-gb", "2",
                "--prompt-file", str(prompt_path), "--output", str(output)]

    def generate(self, prompt: str) -> bytes:
        load_dotenv()
        python = self.root / "image-runtime/bin/python"
        cache = self.root / "image-models"
        snapshot = cache / "hub/models--filipstrand--Z-Image-Turbo-mflux-4bit/snapshots" / PARAMETERS["model_revision"]
        if os.getenv("SCENE_IMAGE_PROVIDER") != "mflux" or not python.is_file() or not snapshot.is_dir():
            raise MissingProviderConfigurationError("Local MFLUX runtime/model not configured")
        import fcntl  # This optional provider targets Apple Silicon, not the text provider's platform.
        self.root.mkdir(parents=True, exist_ok=True)
        with (self.root / "scene-image.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise ProviderRequestError("Another local image is still running; no automatic retry") from error
            with tempfile.TemporaryDirectory(prefix="scene-image-", dir=self.root) as directory:
                directory = Path(directory)
                prompt_path = directory / "prompt.txt"
                output = directory / "preview.png"
                prompt_path.write_text(prompt, encoding="utf-8")
                command = self.command(prompt_path, output)
                env = {
                    "PATH": os.defpath,
                    "HOME": str(directory),
                    "TMPDIR": str(directory),
                    "PYTHONUTF8": "1",
                    "HF_HOME": str(cache),
                    "HF_HUB_OFFLINE": "1",
                    "TRANSFORMERS_OFFLINE": "1",
                    "HF_HUB_DISABLE_IMPLICIT_TOKEN": "1",
                    "HF_HUB_DISABLE_TELEMETRY": "1",
                    "DO_NOT_TRACK": "1",
                }
                process = subprocess.Popen(
                    command, env=env, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL, start_new_session=True,
                )
                try:
                    process.wait(timeout=PARAMETERS["timeout_seconds"])
                except subprocess.TimeoutExpired as error:
                    with suppress(ProcessLookupError):
                        os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                    raise ProviderTimeoutError("MFLUX exceeded 180 seconds") from error
                if process.returncode or not output.is_file() or output.stat().st_size > MAX_BYTES:
                    raise ProviderRequestError("MFLUX failed to produce a valid sketch")
                return validate_png(output.read_bytes())


SKETCH_STYLE = (
    "A single full-frame HAND-DRAWN GRAPHITE PENCIL LINE DRAWING, not a photograph. "
    "Use visible thin, slightly irregular pencil contours, a few light hatch marks and large untouched white areas. "
    "All people, clothing, props and scenery are part of the same monochrome line drawing. "
    "The frame depicts the scene itself. No sheet of paper, pencil, drawing in progress or inset frame."
)
FILM_LIMIT = re.compile(r"^(?:không|chỉ|no|only|never|without|do not)\b", re.I)


def _cast_for_frame(scene, outline, action, speakers=()):
    names = cast_names([scene])
    speaking = {normalized(speaker) for speaker in speakers}
    visible = [name for name in names if contains(action, normalized(name))
               or normalized(name) in speaking]
    origin = outline.provenance.get(f"m2:{scene.id}:characters") if outline else None
    alone = any(contains(action, sign) for sign in ("một mình", "alone"))
    use_visible = bool(visible and (alone or (origin and not origin.is_author_choice and origin.origin == "ai_proposal"))
                       and not any(char.isdigit() for char in scene.characters))
    cast = ", ".join(visible) if use_visible and visible != names else scene.characters
    allowed = {normalized(name) for name in (visible if use_visible else names)} | speaking
    excluded = ({normalized(name) for name in cast_names(outline.scenes)} - allowed) if allowed and outline else set()
    return cast or ", ".join(dict.fromkeys(speakers)), excluded


def _same_set_choices(scene: Scene, outline: SceneOutline | None) -> dict[str, str]:
    choices = dict(scene.staging_choices)
    if outline is None or not scene.location.strip():
        return choices
    index = next(i for i, item in enumerate(outline.scenes) if item.id == scene.id)
    cast = set(map(normalized, cast_names([scene])))
    time = normalized(scene.time)
    for previous in reversed(outline.scenes[:index]):
        if normalized(previous.location) != normalized(scene.location):
            break
        for key in ("setting", "color", "costume"):
            if key == "costume" and (
                not set(map(normalized, cast_names([previous]))) <= cast
                or (time != normalized(previous.time) and time not in {"liền sau đó", "ngay sau đó", "continuous"})
            ):
                continue
            if not choices.get(key) and (detail := previous.staging_choices.get(key)):
                choices[key] = detail
    return choices


def _frame_limits(values, excluded):
    return [value for value in values if value.strip() and not any(contains(value, name) for name in excluded)]


def _author_limits(constraints, excluded):
    # General restrictions can constrain a frame. Plot and duration notes are not scene action.
    return _frame_limits([part for text in constraints for part in action_sentences(text) if FILM_LIMIT.match(part)],
                         excluded)


def sketch_prompt(scene, context, instructions: str, *, outline: SceneOutline | None = None) -> str:
    cast, excluded = _cast_for_frame(scene, outline, scene.action)
    staging = _same_set_choices(scene, outline)
    details = [staging[key] for key in (
        "blocking", "performance", "setting", "lighting", "color", "costume", "composition", "shot", "angle", "moment"
    ) if key in staging]
    limits_from_author = _frame_limits([scene.keep_or_avoid], excluded) + _author_limits(context.constraints, excluded)
    values = [instructions, scene.action, scene.location, scene.time, *_frame_limits(details, excluded), *limits_from_author]
    sentences = [value if value.rstrip().endswith((".", "!", "?")) else value + "."
                 for value in values if value.strip()]
    limits = []
    if instructions.strip():
        limits.append("Scene constraints take priority over depiction refinements.")
    if scene.staging_choices.get("color", "").strip():
        limits.append("Render stated colors through graphite tonal differences, keeping the drawing monochrome.")
    limits.append("Do not invent an event or resolve an open ending. Use monochrome graphite across the whole frame: "
                  "no photograph, text, labels, captions, speech bubbles or panel grid.")
    cast_sentence = [f"On-screen cast for this frame only: {cast.rstrip('.')}."] if cast.strip() else []
    return "\n\n".join([SKETCH_STYLE, *cast_sentence, " ".join(sentences), " ".join(limits)])


def screenplay_sketch_prompt(scene: ScriptScene, screenplay: Screenplay, instructions: str) -> str:
    action = "\n".join(block.text for block in scene.blocks if block.kind == "action" and block.text.strip())
    outline = screenplay.source_outline
    source = next(item for item in outline.scenes if item.id == scene.source_scene_id)
    speakers = [block.speaker for block in scene.blocks if block.kind == "dialogue"]
    cast, excluded = _cast_for_frame(source, outline, action, speakers)
    sections = [SKETCH_STYLE]
    if cast.strip():
        sections.append(f"On-screen cast for this frame only: {cast.rstrip('.')}.")
    sections.append(f"Saved screenplay scene\n{scene.heading}\n{action}")
    # An author may have changed the location in the saved screenplay heading.
    if normalized(scene.heading) == normalized(source.title) or contains(scene.heading, normalized(source.location)):
        staging = _same_set_choices(source, outline)
        design = _frame_limits([staging.get(key, "") for key in ("setting", "costume", "color", "lighting")], excluded)
        if design:
            sections.append("Saved visual details, when consistent with the saved screenplay action\n" + "\n".join(design))
    if instructions.strip():
        sections.append(f"Depiction request\n{instructions}")
    constraints = _frame_limits([source.keep_or_avoid], excluded) + _author_limits(outline.source.context.constraints, excluded)
    if constraints:
        sections.append("Author constraints\n" + "\n".join(constraints))
    sections.append(
        "Draw a moment from the saved scene. Depiction requests must follow the saved action and author constraints. "
        "Do not invent events or resolve an open ending. No photograph, text, labels, captions, or speech bubbles."
    )
    return "\n\n".join(sections)
