import base64
import hashlib
import json
from pathlib import Path

import pytest
from pypdf import PdfReader

FILES = Path(__file__).resolve().parents[2] / "frontend/public"
LINES = {"before": "Mẹ cảm ơn con đã đi mua vải.", "after": "Ngồi xuống ăn với mẹ đi."}


@pytest.mark.parametrize("variant", LINES)
def test_sample_pdf(variant):
    path = FILES / f"vai-dau-mua-v1-{variant}.pdf"
    assert path.is_file(), f"Missing downloadable screenplay {path.name}"
    manifest = json.loads((FILES.parent / "app/sample/tour/files.json").read_text())
    digest = base64.b64encode(hashlib.sha256(path.read_bytes()).digest()).decode()
    assert manifest[variant] == {"name": path.name, "integrity": f"sha256-{digest}"}
    pdf = PdfReader(path)
    assert pdf.metadata.title == "Vải đầu mùa"
    text = " ".join(" ".join(page.extract_text() for page in pdf.pages).split())
    headings = ["1. NỘI. BẾP NHÀ HUY", "2. NGOẠI. SẠP HOA QUẢ", "3. NGOẠI. ĐƯỜNG VỀ NHÀ",
                "4. NỘI. BẾP NHÀ HUY"]
    offsets = [text.index(heading) for heading in headings]
    assert sorted(offsets) == offsets
    assert text.endswith("MẸ " + LINES[variant])
    for key, line in LINES.items():
        assert text.count(line) == int(key == variant)
