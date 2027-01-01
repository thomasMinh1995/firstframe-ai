"""Run with Python and Node 24 to rebuild both public Vải đầu mùa PDFs offline."""
import base64
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

BACKEND = Path(__file__).resolve().parents[1]
FRONTEND = BACKEND.parent / "frontend"
sys.path.insert(0, str(BACKEND))


def generate():
    from app.application.screenplay_pdf import render_pdf

    manifest = {}
    read_scene_data = (
        "const {sampleScreenplay}=require('./app/sampleProject.ts');"
        "console.log(JSON.stringify(sampleScreenplay(process.argv[1])))"
    )
    for variant in ("before", "after"):
        source = subprocess.check_output(
            ["node", "-e", read_scene_data, variant],
            cwd=FRONTEND,
        )
        scenes = json.loads(source, object_hook=lambda data: SimpleNamespace(**data))
        for number, scene in enumerate(scenes, 1):
            scene.heading = f"{number}. {scene.heading}"
        story = SimpleNamespace(
            draft=SimpleNamespace(title="Vải đầu mùa"),
            context=SimpleNamespace(idea="", constraints=[]),
        )
        script = SimpleNamespace(scenes=scenes, source_outline=SimpleNamespace(source=story))
        pdf = render_pdf(SimpleNamespace(screenplay=script, document_language="vi"))
        name = f"vai-dau-mua-v1-{variant}.pdf"
        (FRONTEND / "public" / name).write_bytes(pdf)
        digest = base64.b64encode(hashlib.sha256(pdf).digest()).decode()
        manifest[variant] = {"name": name, "integrity": f"sha256-{digest}"}
    (FRONTEND / "app/sample/tour/files.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    generate()
