from copy import deepcopy
from io import BytesIO

import pytest
from pypdf import PdfReader
from test_projects import payload, project_client
from test_authentication import screenplay_sketch_request, signed_in
from test_screenplay_pdf import exported, keep_pdf_sketch, pdf_colors
from test_screenplay_selection import select, written
from test_screenplays import edit

from app.api.routes import projects, scene_sketches
from app.api.schemas.projects import ScreenplaySelection
from app.application.screenplay_pdf import filename, render_pdf


def text(data):
    return "\n".join(page.extract_text() for page in PdfReader(BytesIO(data)).pages)


def test_language_only_save_never_relabels_read_script_or_download(written):
    client, provider, p = written
    count = len(provider.requests)
    url = "/api/projects/" + p["id"]
    before = p["screenplay"]
    p = client.put(url, json={**payload(p), "response_language": "en"}).json()
    first = select(client, p)[0].json()
    choice = first["screenplay_handoff"]
    assert choice["document_language"] == "vi"
    assert choice["screenplay"] == before
    initial = exported(client, first, choice["id"]).content
    change = edit(first)
    change["screenplay"]["scenes"][1]["blocks"][0]["text"] = "I will wait for you."
    edited = client.put(url, json=change).json()
    assert edited["screenplay"]["writing_language"] == "en"
    selected = select(client, edited)[0].json()
    assert selected["screenplay_handoff"]["document_language"] == "en"
    result = text(exported(client, selected).content)
    assert "Cha đặt thư." in result and "I will wait for you." in result
    version = next(v for v in selected["screenplay_versions"] if v["screenplay"] == before)
    history = select(client, selected, version["id"])[0].json()
    assert history["screenplay_handoff"]["document_language"] == "vi"
    assert exported(client, history).content == initial
    assert exported(client, history, choice["id"]).content == initial
    assert len(provider.requests) == count


@pytest.mark.parametrize("target", ["vi", "en"])
def test_labels_and_missing_illustration_follow_frozen_selection(written, target):
    client, _, p = written
    saved = select(client, p)[0].json()["screenplay_handoff"]
    raw = deepcopy(saved)
    raw["document_language"] = target
    source = raw["screenplay"]["source_outline"]["source"]
    source["response_language"] = "vi" if target == "en" else "en"
    source["context"]["constraints"].append("Thời lượng mục tiêu: 3 phút")
    selection = ScreenplaySelection.model_validate(raw)
    images = {selection.screenplay.scenes[0].id: None}
    data = render_pdf(selection, illustrations=images)
    content = text(data)
    assert ("Target duration" if target == "en" else "Thời lượng mục tiêu") in content
    assert ("illustration" if target == "en" else "Ảnh minh họa") in content
    suffix = "-with-images.pdf" if target == "en" else "-kem-anh.pdf"
    assert filename(selection, illustrated=True).endswith(suffix)
    assert data == render_pdf(selection, illustrations=images)


def test_legacy_auto_english_pdf_uses_old_label_and_filename(written):
    client, _, p = written
    p = select(client, p)[0].json()
    store = projects.get_project_store()
    raw = store.get(p["id"])
    frozen = raw["screenplay_selections"][-1]
    frozen.pop("document_language", None)
    script = frozen["screenplay"]
    script.pop("writing_language", None)
    source = script["source_outline"]["source"]
    source["response_language"] = "auto"
    source["context"]["idea"] = "A mother and her daughter are waiting for the train."
    source["context"]["constraints"].append("Target duration: 3 minutes")
    p = store.save(raw, p["revision"])
    url = "/api/projects/" + p["id"]
    loaded = client.get(url).json()
    old = exported(client, loaded).content
    assert "Thời lượng mục tiêu" in text(old)
    assert "document_language" not in loaded["screenplay_handoff"]
    assert filename(ScreenplaySelection.model_validate(frozen), illustrated=True).endswith("-kem-anh.pdf")
    assert exported(client, loaded).content == old
    assert store.get(p["id"]) == p


def test_selecting_a_legacy_script_does_not_invent_a_target(written):
    client, _, p = written
    store = projects.get_project_store()
    raw = store.get(p["id"])
    raw["screenplay"].pop("writing_language", None)
    raw["response_language"] = "en"
    p = store.save(raw, p["revision"])
    chosen = select(client, p)[0].json()["screenplay_handoff"]
    assert chosen["screenplay"] == raw["screenplay"]
    assert "document_language" not in chosen


def test_auto_resolves_a_new_version_once_without_overwriting_the_idea_or_old_selection(written):
    client, provider, p = written
    before = len(provider.requests)
    store = projects.get_project_store()
    base = "/api/projects/" + p["id"]
    raw = store.get(p["id"])
    source = raw["screenplay"]["source_outline"]["source"]
    source["response_language"] = "auto"
    source["context"]["idea"] = "A mother and her daughter are waiting for the train."
    source["context"]["constraints"].append("Target duration: 3 minutes")
    store.save(raw, p["revision"])
    p = client.get(base).json()
    changed = edit(p)
    changed["screenplay"]["scenes"][1]["blocks"][0]["text"] = "Wait for me."
    saved = client.put(base, json={**changed, "response_language": "auto"}).json()
    assert saved["screenplay"]["writing_language"] == "en"
    result, cmd = select(client, saved)
    first = result.json()
    chosen = first["screenplay_handoff"]
    assert chosen["document_language"] == "en"
    assert chosen["screenplay"]["source_outline"]["source"] == source
    pdf = exported(client, first).content
    assert "Target duration" in text(pdf) and "Cha đặt thư." in text(pdf)
    after = client.put(base, json={**payload(first), "response_language": "vi"}).json()
    assert client.post(base + "/screenplay-selections", json=cmd).json() == after
    assert exported(client, after).content == pdf
    assert client.post(base + "/screenplay-selections",
                       json={**cmd, "document_language": "vi"}).status_code == 422
    assert client.get(base).json() == after and len(provider.requests) == before


@pytest.mark.parametrize("invalid", ["auto", "fr", 1, False, []])
def test_no_arbitrary_document_language_in_stored_selections(written, invalid):
    from pydantic import ValidationError

    client, _, p = written
    frozen = select(client, p)[0].json()["screenplay_handoff"]
    with pytest.raises(ValidationError):
        ScreenplaySelection.model_validate({**frozen, "document_language": invalid})


def test_illustrated_download_keeps_the_selected_language_even_after_losing_an_image(screenplay_sketch_request):
    client, url, p, _, provider = screenplay_sketch_request
    change = edit(p)
    change["screenplay"]["scenes"][0]["blocks"][0]["text"] = "An leaves the letter sealed."
    p = client.put(url, json={**change, "response_language": "en"}).json()
    scene = p["screenplay"]["scenes"][0]
    p, asset = keep_pdf_sketch(client, url, p, provider, scene, "green")
    chosen = select(client, p)[0].json()
    count = len(provider.requests)
    frozen = chosen["screenplay_handoff"]
    path = f"{url}/screenplay-selections/{frozen['id']}/pdf?include_images=true"
    result = client.get(path)
    assert result.status_code == 200
    assert result.headers["content-disposition"].endswith(frozen["id"] + '-with-images.pdf"')
    assert pdf_colors(PdfReader(BytesIO(result.content)).pages) == [(0, 128, 0)]
    client.put(url, json={**payload(chosen), "response_language": "vi"}).raise_for_status()
    assert client.get(path).content == result.content
    file = scene_sketches.get_image_store().path(p["id"], asset["asset_id"])
    file.write_bytes(b"broken")
    missing = client.get(path)
    assert "The selected illustration is no longer available." in text(missing.content)
    assert missing.content == client.get(path).content
    assert client.get(url).json()["screenplay_handoff"] == frozen
    assert len(provider.requests) == count
