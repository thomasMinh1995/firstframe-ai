"""Paired Writer diagnostics. Run offline, one isolated interpreter per job.

python -m scripts.writer_filter_benchmark project.json receipt.json --trace observations.json
The private QA receipt contains the scene number n, model, parsed provider
response, raw, stored blocks or rejection, project_sha256 and trace fingerprints. Feed both branches the same
receipt. The diagnostic before view is never an approved script.
Use --recheck only after verifying the original replay at its original revision.
It measures filtering on the recorded answer, never performance of a new prompt.
"""
import argparse
import json
import re
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from app.api.schemas.projects import ProjectResponse, ScreenplayProposal
from app.application import scene_development as sd, scene_dialogue as dlg
from app.application import screenplay_writing as sw, short_film_beats as sf
from app.application.ai_provider import (
    MalformedProviderResponseError, ProviderMetadata, StructuredResult,
    response_schema, strict_json_instructions,
)
from app.application.screenplay_composition import sentences
from app.application.workflow_tracing import fingerprints


def verify(expected, observed):
    for field in ("input", "prompt", "schema", "parsed"):
        key = field + "_sha256"
        value = expected.get(key)
        if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value) or observed.get(key) != value:
            raise ValueError(f"Missing or changed {field} fingerprint")


def before(plan, beats, response):
    """Interleave proposals at their declared positions, without suppressing repeats."""
    rows = []
    leads = response["lead_ins"]
    turns = response.get("dialogue", [])
    positions = [t["after_action"] for t in turns]
    if isinstance(leads, list) and len(leads) == len(beats):
        beats = [dict(b, lead_in=str(i)) for i, b in enumerate(beats)]
        leads = {str(i): line for i, line in enumerate(leads)}
    if positions != sorted(positions) or any(i < 0 or i >= len(beats) for i in positions):
        raise ValueError("Cannot reconstruct out-of-order dialogue")
    if not isinstance(leads, dict) or set(leads) != {b["lead_in"] for b in beats if "lead_in" in b}:
        raise ValueError("Expected named lead-ins")

    def add(origin, slot, text, speaker=""):
        rows.append(dict(kind="dialogue" if speaker else "action", speaker=speaker,
                         text=text, slot=slot, origin=origin))

    for i, (beat, action) in enumerate(zip(beats, plan.actions, strict=True)):
        line = plan.authored_speech.get(i)
        if i in plan.reported:
            action, line = plan.reported[i]
        standalone = i in plan.authored_speech or (line and not action)
        detail = leads.get(beat.get("lead_in"), "").strip()
        if standalone and detail:
            add("lead", i, detail)
        for t in turns:
            if t["after_action"] == i:
                add("dialogue", i, t["text"], t["speaker"])
        if not standalone:
            if detail:
                add("lead", i, detail)
            if i not in plan.spoken_beats:
                add("outline", i, action)
        if line:
            add("locked", i, line.text, line.speaker)
    if plan.closing:
        add("locked", len(beats), plan.closing.text, plan.closing.speaker)
    return rows


def extra_gesture(sentence, present):
    """Additional actor-bound reactions, without introducing prop changes or new events."""
    text = sd.normalized(sentence)
    for actor in present:
        prefix = sd.normalized(actor) + " "
        if not text.startswith(prefix):
            continue
        tail = sd.MODIFIER.sub("", text[len(prefix):])
        if re.fullmatch(
            r"(?:hạ (?:ánh mắt|tầm mắt|mi mắt)|chùng vai|khép nhẹ đôi môi|nhún nhẹ vai|"
            r"nhíu (?:đôi )?(?:lông mày|mày)|khẽ nhăn mặt|"
            r"nhấp nhổm|nghiêng (?:người|mình) (?:về phía trước|sang một bên)|"
            r"chùng (?:hai )?đầu gối|nén (?:một )?tiếng thở dài|"
            r"(?:cúi|ngẩng|ngước) (?:đầu|mặt) (?:lên|xuống)(?: một chút)?|"
            r"(?:khẽ )?(?:mím môi|chớp mắt|hít một hơi)(?: nhẹ)?)[.]", tail
        ):
            return True
        if len(present) == 2:
            for other in present:
                if other != actor and re.fullmatch(
                    r"(?:quan sát|dõi mắt theo|chăm chú nhìn|nhìn theo|hướng mắt về) "
                    r"(?:đôi tay |bàn tay |nét mặt )(?:của )?" + re.escape(sd.normalized(other)) + r"[.]", tail
                ):
                    return True
    return False


@contextmanager
def relaxed(source):
    """QA only. Preserve all post-render checks. Do not relax explicit performance limits."""
    limits = sd.normalized(source.get("scene_limits") or "")
    if source.get("author_request") or re.search(
        r"\b(?:chỉ (?:một|được|có một động tác)|không (?:được|thêm|nói|cử động)|"
        r"im lặng|im phăng phắc|yên lặng|bất động|cấm|tránh|đứng yên)\b", limits
    ):
        yield
        return
    safe, ordered = sd._safe_reaction, sf.in_sequence

    def gesture(sentence, here, *args, **kwargs):
        return safe(sentence, here, *args, **kwargs) or extra_gesture(sentence, here)

    def speech(turn, slot, previous, context, reserved, **kwargs):
        if ordered(turn, slot, previous, context, reserved, **kwargs):
            return True
        words = sd.normalized(turn["text"])
        # One short follow-up from the other speaker after an acknowledgement.
        return (len(previous) == 1 and previous[0]["speaker"] != turn["speaker"]
                and dlg.REPLY.match(sd.normalized(previous[0]["text"])) is not None
                and not dlg.WORK.search(words) and not dlg.REPLY.match(words)
                and not context["required_coordination_after_action"]
                and str(slot) not in context["cooperation"] and slot in context["dialogue_after_action"]
                and len(words.split()) <= 10 and ordered(turn, slot, [], context, reserved, **kwargs))

    with patch.object(sd, "_safe_reaction", gesture), patch.object(sf, "in_sequence", speech):
        yield


def paired_fingerprints(record, request, observed, report):
    """Permit new directions, never a new beat, slot, scene, cast, author request or schema."""
    old_input = observed["input_sha256"]
    if old_input != record["input_sha256"]:
        data = json.loads(request.input_text)
        if not isinstance(data.pop("rehearsal", None), dict):
            raise ValueError("Changed Writer input without rehearsal")
        core = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        old_input = fingerprints(input=core)["input_sha256"]
    verify(record, dict(observed, input_sha256=old_input, prompt_sha256=record["prompt_sha256"]))
    report.update(observed, prompt_changed=record["prompt_sha256"] != observed["prompt_sha256"],
                  added_rehearsal=old_input != observed["input_sha256"])


class Replay:
    def __init__(self, record, *, report=None):
        self.report = report
        self.record = record
        self.metadata = ProviderMetadata("gemini", record["model"])
        self.used = False

    def request_structured(self, request):
        if self.used or request.stage != "screenplay_generation":
            raise ValueError("Expected exactly one Writer request")
        self.used = True
        parsed = verify_receipt(self.record, request.response_model)
        observed = fingerprints(
            input=request.input_text, parsed=parsed, prompt=strict_json_instructions(request),
            schema=json.dumps(response_schema(request, "gemini"), ensure_ascii=False, sort_keys=True),
        )
        if self.report is None:
            verify(self.record, observed)
        else:
            paired_fingerprints(self.record, request, observed, self.report)
        return StructuredResult(output=parsed, model=self.metadata.model)


def ledger(before_rows, after_rows, *, cast=()):
    """Reserve exact matches first. Attribute a repaired actor echo separately in paired QA."""
    def split(rows):
        for row in rows:
            parts = sentences(row["text"]) if row["kind"] == "action" else [row["text"]]
            for text in parts:
                yield dict(row, text=text.strip())

    def key(row):
        return row["kind"], row["speaker"], row["text"]

    source = list(split(before_rows))
    remaining = dict(enumerate(split(after_rows or [])))
    anchor = {}
    # Approved beats are suffixes of actions. Reserve those and locked lines first.
    limit = len(remaining)
    for i in reversed(range(len(source))):
        row = source[i]
        if row["origin"] not in ("outline", "locked"):
            continue
        j = next((k for k in reversed(remaining) if k < limit and key(remaining[k]) == key(row)), None)
        if j is not None:
            anchor[i] = j
            del remaining[j]
            limit = j
    for i, row in enumerate(source):
        if after_rows is None:
            row["match"] = "unverified"
        elif i in anchor:
            row.update(match="exact", index=anchor[i])
        elif row["origin"] in ("outline", "locked"):
            row["match"] = "absent"
        else:
            left = max((v for k, v in anchor.items() if k < i), default=-1)
            right = min((v for k, v in anchor.items() if k > i), default=float("inf"))
            same = [j for j, b in remaining.items() if left < j < right and key(b) == key(row)]
            if same:
                j = same[0]
                row.update(match="exact", index=j)
                del remaining[j]
            else:
                row["match"] = "absent"
    for i, row in enumerate(source):
        if row["match"] != "absent" or row["origin"] != "lead" or row["kind"] != "action":
            continue
        names = [name + " " for name in cast if name and row["text"].startswith(name + " ")]
        if len(names) != 1 or not row["text"].startswith(names[0] * 2) or row["text"].startswith(names[0] * 3):
            continue
        cleaned = row["text"][len(names[0]):]
        low = max((v for k, v in anchor.items() if k < i), default=-1)
        high = min((v for k, v in anchor.items() if k > i), default=float("inf"))
        hit = next((j for j, b in remaining.items() if low < j < high and key(b) == ("action", "", cleaned)), None)
        if hit is not None:
            row.update(match="actor_echo", index=hit, rendered=cleaned)
            del remaining[hit]
    for row in source:
        if row["match"] == "absent" and row["origin"] in ("lead", "dialogue"):
            j = next((j for j, b in remaining.items() if key(b) == key(row)), None)
            if j is not None:
                row.update(match="moved", index=j)
                del remaining[j]
    return source + [dict(b, match="unattributed", index=j) for j, b in remaining.items()]


def verify_trace(record, trace):
    """Require one provider observation and one Writer span for this scene in an exported trace."""
    ctx = (record["tid"], record["sha"], record["environment"])
    rows = [r for r in trace["rows"] if r["meta"].get("scene_sha256") == record["scene_sha256"]]
    if (not all(ctx) or trace["tid"] != ctx[0] or len(rows) != 2
            or any((r["tid"], r["release"], r["env"]) != ctx for r in rows)):
        raise ValueError("Missing, ambiguous or unrelated trace")
    gen, = [r for r in rows if r["name"] == "screenplay_generation"]
    writer, = [r["meta"] for r in rows if r["name"] == "writer"]
    verify(record, gen["meta"])
    if "input_sha256" in writer and writer["input_sha256"] != record.get("project_sha256"):
        raise ValueError("Different Writer input")
    if record.get("response_model", record["model"]) != record["model"]:
        raise ValueError("Different returned model")
    if (gen["model"] != record["model"] or gen["meta"]["status"] != "completed"
            or gen["meta"]["raw_sha256"] != record["raw_sha256"]
            or writer["scene_number"] != record["n"]):
        raise ValueError("Different generation")
    if record.get("stored"):
        if (writer["status"] != "completed"
                or writer["value_sha256"] != fingerprints(value=record["stored"])["value_sha256"]):
            raise ValueError("Different Writer result")
    elif writer["status"] != "failed":
        raise ValueError("Unconfirmed rejection")


def verify_receipt(record, model=None):
    raw = record.get("raw")
    if not isinstance(raw, str) or fingerprints(raw=raw)["raw_sha256"] != record.get("raw_sha256"):
        raise ValueError("Raw response missing or changed")
    parsed = model.model_validate_json(raw) if model else json.loads(raw)
    if (parsed.model_dump(mode="json") if model else parsed) != record["parsed"]:
        raise ValueError("Different parsed response")
    if not record.get("stored") and record.get("error") != "MalformedProviderResponseError":
        raise ValueError("Missing Writer outcome")
    return parsed


def frozen_proposal(data, record):
    if sha256(data).hexdigest() != record["project_sha256"]:
        raise ValueError("Different frozen input")
    p = ProjectResponse.model_validate_json(data)
    n = record["n"]
    if not p.scene_source_is_current or not p.screenplay_source_is_current or not 1 <= n <= len(p.screenplay.scenes):
        raise ValueError("Stale or missing scene")
    target = p.screenplay.scenes[n-1]
    if target.blocks or fingerprints(scene=target.id)["scene_sha256"] != record["scene_sha256"]:
        raise ValueError("Unexpected Writer target")
    return ScreenplayProposal(
        id=str(uuid4()), created_at=p.updated_at, source_revision=p.revision,
        source_content=p.content_key(), source_screenplay=p.screenplay,
        source_outline=p.scene_outline, target_scene_id=target.id,
        prompt_version=sw.PROMPT_VERSION, target_language="vi",
    )


def compare(data, record):
    return _run(frozen_proposal(data, record), record)


def recheck(data, record, trace):
    """Refilter a verified, fixed response. A newly blocked outline has no candidate result."""
    verify_trace(record, trace)
    proposal = frozen_proposal(data, record)
    outline = proposal.source_screenplay.source_outline
    if sw.outline_cut_problem(outline.source.context, outline.scenes):
        parsed = verify_receipt(record)
        if fingerprints(parsed=parsed).get("parsed_sha256") != record["parsed_sha256"]:
            raise ValueError("Different parsed response")
        return dict(status="blocked_before_writer", original=record.get("stored"), current=None, before=None)
    return _run(proposal, record, paired=True)


def _run(proposal, record, *, paired=False):
    result = {}
    original = sf.ShortFilmBeats.render

    def capture(plan, response, *args, **kwargs):
        source = json.loads(plan.request.input_text)
        try:
            result["before"] = before(plan, source["approved_beats"], response)
        except ValueError as error:
            result.update(before=None, unverified=str(error))
        result["cast"] = plan.cast
        result["source"] = source
        return original(plan, response, *args, **kwargs)

    def write():
        provider = Replay(record, report=result if paired else None)
        try:
            out = sw.write_scene(proposal.model_copy(deep=True), provider)
        except MalformedProviderResponseError:
            if "before" not in result:
                raise
            return None
        if not provider.used:
            raise ValueError("Missing generation")
        if paired:
            result.update(performance=out.parameters.get("performance"), timing=out.parameters.get("scene_timing"))
        return [b.model_dump(include={"speaker", "text", "kind"}) for b in out.scene.blocks]

    with patch.object(sf.ShortFilmBeats, "render", capture):
        result["current"] = write()
    if paired:
        result.pop("source")
        result.update(original=record.get("stored"), status="replayed" if result["current"] else "rejected")
        if result["before"] is not None:
            result["ledger"] = {k: ledger(result["before"], result[k], cast=result["cast"])
                                for k in ("original", "current")}
        return result
    if result["current"] != record.get("stored"):
        raise ValueError("Replay differs from the recorded outcome")
    with relaxed(result.pop("source")):
        result["relaxed"] = write()
    if result["current"] != write():
        raise ValueError("Baseline changed after QA")
    if result["before"] is not None:
        result["ledger"] = {k: ledger(result["before"], result[k]) for k in ("current", "relaxed")}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--recheck", action="store_true", help="Refilter original response after prompt changes")
    args = parser.parse_args()
    record = json.loads(args.receipt.read_bytes())
    trace = json.loads(args.trace.read_bytes())
    data = args.project.read_bytes()
    if args.recheck:
        result = recheck(data, record, trace)
    else:
        verify_trace(record, trace)
        result = compare(data, record)
    print(json.dumps(result, ensure_ascii=False))
