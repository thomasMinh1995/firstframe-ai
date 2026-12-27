"""Public, synthetic selections. Never load a project outside the fixture."""
from copy import deepcopy
from hashlib import sha256
from uuid import uuid4

import pytest
from test_projects import project_client
from test_screenplay_selection import select, written
from test_screenplays import block, edit

from app.api.schemas.projects import ScreenplaySelection
from app.application.screenplay_pdf import render_pdf


@pytest.fixture
def selected(written):
    client, _, project = written
    return select(client, project)[0].json()["screenplay_handoff"]


def test_review_by_id_survives_edits_without_writing_or_generating(written):
    client, provider, project = written
    base = f"/api/projects/{project['id']}"
    project = select(client, project)[0].json()
    saved = project["screenplay_handoff"]
    url = base + "/screenplay-selections/" + saved["id"] + "/print-review"
    before = len(provider.requests)
    result = client.get(url)
    assert result.status_code == 200 and result.headers["cache-control"] == "no-store"
    body = edit(project)
    body["screenplay"]["scenes"][0]["blocks"][0]["text"] = "Cha chờ."
    edited = client.put(base, json=body).json()
    later = select(client, edited)[0].json()
    assert client.get(url).json() == result.json()
    assert result.json()["selection_id"] == saved["id"]
    assert result.json()["version"] == saved["screenplay"]["version"]
    assert client.get(url.replace(saved["id"], str(uuid4()))).status_code == 404
    assert client.get(base).json() == later and len(provider.requests) == before


def review(data, items):
    from app.application.print_review import preflight
    data["screenplay"]["scenes"][0]["blocks"] = items
    selection = ScreenplaySelection.model_validate(data)
    original = selection.model_dump()
    result = preflight(selection)
    assert selection.model_dump() == original
    return result


def test_local_evidence_and_separate_text_and_font_diagnostics(selected):
    lines = [block(text="Cha vẽi vải."), block(text="Cha thấy ký tự Ƹ."), block(text="Cha cầm 🪁.")]
    result = review(selected, lines)
    for group, code, at in [("warnings", "spelling", 0), ("warnings", "unusual_character", 1),
                            ("violations", "unsupported_glyph", 2)]:
        assert any(x["code"] == code and x["block"] == lines[at]["id"] and x["scene"] == 1
                   for x in result[group])


def test_permission_and_result_have_different_positions(selected):
    items = [block(text="Con gái mở ngăn kéo."), block("dialogue", "Con mở nhé."),
             block("dialogue", "Giờ thì trượt mượt rồi đấy."), block(text="Khóa trượt qua chỗ mắc.")]
    codes = {v["code"] for v in review(selected, items)["warnings"]}
    assert {"late_offer", "early_result"} <= codes
    right = review(selected, [items[1], items[0], items[3], items[2]])
    assert not {"late_offer", "early_result"} & {v["code"] for v in right["warnings"]}


def test_timing_and_silence_do_not_require_a_third_scene_or_extra_line(selected):
    src = selected["screenplay"]["source_outline"]["source"]["context"]
    src["constraints"] = ["Thời lượng mục tiêu: 2–3 phút.", "Cảnh một im lặng."]
    result = review(selected, [block(text="Cha gấp thư. Đồng thời, con gái ngồi xuống. Cha im lặng 6 giây.")])
    a, b = result["scenes"]
    assert a["estimated_seconds"] == 10 and a["silent"] and not b["silent"]
    assert result["target_seconds"] == [120, 180] and result["estimated_seconds"] == 10 + b["estimated_seconds"]
    assert not result["violations"] and result["read_seconds"] is None


def test_repetitions_are_editorial_and_an_authored_echo_is_not_a_failure(selected):
    items = [block(text="Cha gật đầu."), block(text="Cha gật đầu."),
             block("dialogue", "Cha ơi, đợi con."), block("dialogue", "Cha ơi, đợi con.")]
    result = review(selected, items)
    assert {"repeated_action", "repeated_line"} <= {v["code"] for v in result["warnings"]}
    assert not result["violations"]
    selected["screenplay"]["source_outline"]["scenes"][0]["action"] = "Cha gật đầu. Cha gật đầu."
    assert "repeated_action" not in {v["code"] for v in review(selected, items)["warnings"]}


def test_final_question_is_preserved_once_at_the_cut(selected):
    script = selected["screenplay"]
    src = script["source_outline"]
    quote = "Mai con đi à?"
    src["source"]["context"]["constraints"] = [f'Cha hỏi “{quote}”. Cắt ngay sau câu này.']
    src["scenes"][-1].update(characters="Cha, Con gái", action=f'Cha ngước lên. Cha hỏi: “{quote}”.')
    last = script["scenes"][-1]["blocks"]
    last[:] = [block(text="Cha ngước lên."), dict(block("dialogue", quote), speaker="Cha")]
    assert not review(selected, [block()])["violations"]
    last.append(block(text="Cha đứng lên."))
    assert "locked_line" in {v["code"] for v in review(selected, [block()])["violations"]}


def pdf(root, data):
    raw = render_pdf(ScreenplaySelection.model_validate(data))
    (root / "proof.pdf").write_bytes(raw)
    return dict(selection_id=data["id"], sha256=sha256(raw).hexdigest(), file="proof.pdf", expected_image_ids={})


def test_long_line_repeated_speaker_and_page_mapping(tmp_path, selected):
    from scripts.print_review import verify_print
    line = selected["screenplay"]["scenes"][-1]["blocks"][0]
    line["text"] = "Cha ơi, đợi con… " * 500
    entry = pdf(tmp_path, selected)
    result = verify_print(tmp_path, entry, selected["screenplay"], selected)
    assert result["status"] == "verified" and len(result["pages"][line["id"]]) >= 3
    assert result["sha256"] == entry["sha256"]


@pytest.mark.parametrize("change", ["version", "hash", "selection", "speaker", "order", "tail", "missing"])
def test_do_not_trust_a_digest_alone(tmp_path, selected, change):
    from scripts.print_review import verify_print
    writer = deepcopy(selected["screenplay"])
    entry = pdf(tmp_path, selected)
    if change == "version":
        writer["version"] += 1
    elif change == "selection":
        entry["selection_id"] = str(uuid4())
    elif change == "hash":
        entry["sha256"] = "0" * 64
    elif change == "missing":
        entry.pop("sha256")
    else:
        wrong = deepcopy(selected)
        scenes = wrong["screenplay"]["scenes"]
        if change == "order":
            scenes.reverse()
        elif change == "speaker":
            scenes[-1]["blocks"][0]["speaker"] = "Cha"
        else:
            scenes[-1]["blocks"].append(block(text="Cha bước đi."))
        entry = pdf(tmp_path, wrong)
    assert verify_print(tmp_path, entry, writer, selected)["status"] == (
        "unverified" if change == "missing" else "mismatch")


def test_an_address_does_not_turn_into_a_late_offer(selected):
    items = [block(text="Con gái mở ngăn kéo."), block("dialogue", "Cha mở nhé.")]
    assert "late_offer" not in {x["code"] for x in review(selected, items)["warnings"]}


def test_a_quoted_echo_in_action_also_breaks_the_cut(selected):
    src = selected["screenplay"]["source_outline"]
    src["source"]["context"]["constraints"] = ['Cha hỏi “Mai con đi à?”. Cắt ngay sau câu này.']
    src["scenes"][-1].update(characters="Cha, Con gái", action='Cha ngước lên. Cha hỏi: “Mai con đi à?”.')
    selected["screenplay"]["scenes"][-1]["blocks"] = [dict(block("dialogue", "Mai con đi à?"), speaker="Cha")]
    result = review(selected, [block(text='Trên giấy có câu “Mai con đi à?”.')])
    assert "locked_line" in {x["code"] for x in result["violations"]}


def test_quality_cannot_override_wrong_page_or_missing_proof(tmp_path, selected, monkeypatch):
    from scripts import print_review as qa
    import json
    script = selected["screenplay"]
    entry = dict(pdf(tmp_path, selected), snapshot="selection.json")
    (tmp_path / "writer.json").write_text(json.dumps(script))
    (tmp_path / "selection.json").write_text(json.dumps(selected))
    capture = {"stages": {"pdf": entry, "writer": {"snapshot": "writer.json"}}}
    line = script["scenes"][-1]["blocks"][0]
    ref = dict(page=1, block=line["id"], quote=line["text"])
    score = dict(technical="pass", technical_steps=[], continuity="pass", first_drift=None,
                 quality={"arc": {"level": "clear"}}, stages={"pdf": {"marks": {"stop": {"evidence": [ref]}}}})
    monkeypatch.setattr(qa.v1, "score_run", lambda *a: score)
    assert qa.review(tmp_path, capture, {}, {})["mandatory"] == "pass"
    ref["page"] = 2
    assert qa.review(tmp_path, capture, {}, {})["mandatory"] == "fail"
    entry.pop("sha256")
    assert qa.review(tmp_path, capture, {}, {})["mandatory"] == "unverified"


def test_missing_scene_and_missing_locked_line_are_not_unverified(selected):
    script = selected["screenplay"]
    script["source_outline"]["source"]["context"]["constraints"] = ['Cha hỏi “Mai con đi à?”. Cắt ngay sau câu này.']
    script["scenes"].pop()
    result = review(selected, [block(text="Cha ngước lên.")])
    assert {"scene_order", "locked_line"} <= {x["code"] for x in result["violations"]}


def test_minor_variation_does_not_hide_a_repeated_gesture(selected):
    lines = [block(text="Cha quan sát khung ảnh."), block(text="Cha quan sát chiếc khung ảnh.")]
    assert "repeated_action" in {x["code"] for x in review(selected, lines)["warnings"]}
