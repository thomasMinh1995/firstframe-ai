"""Preserve a confirmed entry when the plan already contains a complete road beat."""
import json
import unicodedata
from uuid import uuid4

import pytest
from test_draft_runs import drafting  # noqa: F401
from test_family_story_turns import parts
from test_projects import payload, project_client, start_project  # noqa: F401
from test_stream_story_transition import CHOICE, CUE, ENTRY, IDEA, PENDING, RULE, TURN, assemble

from app.application.ai_provider import ProviderUnavailableError

OPENING = ("Cảnh một trên đường về, Huy đạp xe với hai túi vải treo hai bên tay lái. "
           "Một túi trượt ra ngoài khiến ghi đông lệch sang trái, Huy bóp phanh và chống chân xuống đất. "
           "Huy xuống xe và kéo hai quai túi sát vào giữa ghi đông.")
DECISION = "Huy quyết định dắt xe đi bộ thay vì tiếp tục đạp."
RESULT = "Bánh trước lăn thẳng và hai túi nằm yên ổn định suốt quãng đường còn lại về nhà."
BODY = DECISION + " " + RESULT


def entry(**kwargs):
    return assemble(**{"start": OPENING, "base": DECISION, "turn": RESULT, "full": True, **kwargs})


@pytest.mark.parametrize("base,turn", [(DECISION, RESULT), (BODY, RESULT), (BODY, None)])
@pytest.mark.parametrize("split", [True, False])
def test_complete_middle_preserves_entry_once(base, turn, split):
    fields = dict(zip(("resolution", "image"), CUE.split(" và nói ")))
    fields["image"] = "và nói " + fields["image"]
    assert entry(base=base, turn=turn, **(fields if split else {})) == (OPENING, BODY, ENTRY + " " + CUE)


def test_evidence_is_not_bound_to_one_name_or_location():
    def change(text):
        return text.replace("Huy", "Tuấn").replace("bếp", "nhà ăn").replace("bàn", "kệ")

    result = entry(idea=unicodedata.normalize("NFD", change(IDEA)), rule=change(RULE),
                   start=change(OPENING), base=change(DECISION))
    assert tuple(unicodedata.normalize("NFC", t) for t in result) == tuple(
        change(t) for t in (OPENING, BODY, ENTRY + " " + CUE))


@pytest.mark.parametrize("options", [
    dict(idea=IDEA.replace(ENTRY, "")), dict(idea=IDEA.replace(ENTRY, ENTRY + " " + ENTRY)),
    dict(idea=IDEA.replace(TURN, "")), dict(idea=IDEA.replace(CHOICE, "")),
    dict(idea=IDEA.replace("Huy đặt", "Lan đặt")), dict(idea=IDEA.replace("Huy đặt", "Huy chưa đặt")),
    dict(idea=IDEA.replace("rồi xoa", "rồi Lan xoa")), dict(idea=IDEA.replace("rồi xoa", "rồi có thể xoa")),
    dict(idea=IDEA.replace("rồi xoa", "rồi nói lời từ biệt và xoa")),
    dict(idea=IDEA.replace("Mẹ thấy", "Lan thấy")), dict(idea=IDEA.replace("kéo ghế", "không kéo ghế")),
    dict(rule=RULE.replace("đặt vải", "đặt cam")), dict(rule=RULE.replace("lăn thẳng", "đứng yên")),
    dict(extra=["Không xoa vết hằn đỏ trên tay."]), dict(extra=["Cảnh hai chỉ có mẹ."]),
    dict(idea=IDEA.replace("xoa vết", "xoa vết hằn rồi mở túi và xoa vết")),
    dict(idea=IDEA.replace("xoa vết", "xoa vết hằn rồi xoa vết")),
    dict(idea=IDEA.replace("xoa vết", "xoa tay và cất chìa khóa rồi xoa vết")),
    dict(rule=RULE.replace("do mẹ nói", "do Huy nói")),
    dict(rule=RULE.replace("chỉ có Huy và mẹ", "chỉ có Huy và Lan")),
    dict(start=OPENING.replace("sang trái", "sang phải")), dict(start=OPENING + " " + ENTRY),
    dict(turn=RESULT.replace("lăn thẳng", "lệch trái")), dict(turn=RESULT + " Huy mở túi."),
    dict(base=DECISION.replace("Huy", "Lan")), dict(base=DECISION.replace("dắt xe", "không dắt xe")),
])
def test_unconfirmed_order_requires_review_without_filling_from_guesswork(options):
    _, middle, ending = entry(**options)
    assert PENDING in middle
    assert ENTRY not in ending


def test_completed_entry_and_author_locks_are_left_alone():
    assert entry(resolution=ENTRY, image=CUE) == (OPENING, BODY, ENTRY + " " + CUE)
    assert entry(fixed={"Ending": "Tác giả đã chọn."})[2] == "Tác giả đã chọn."
    assert entry(fixed={"Middle": "Giữ mốc này."})[2] == CUE
    assert entry(base="Huy nhìn hai túi.", turn="Huy dắt xe.")[2] == CUE


@pytest.mark.parametrize("confirmed", [True, False])
def test_same_ending_reaches_review_and_outline_only_when_confirmed(drafting, monkeypatch, confirmed):
    client, providers = drafting
    request_plan = providers[0].request_structured

    def respond(request):
        result = request_plan(request)
        if request.stage == "reasoning":
            result.output.missing_information = []
        if request.stage == "planning":
            story = result.output.story_plan
            setup, event = OPENING.rsplit(". ", 1)
            story.beginning.setup, story.beginning.key_event = setup + ".", event
            story.middle.escalation, story.middle.turning_point = DECISION, RESULT
            story.ending.resolution, story.ending.final_image = CUE, None
        return result

    monkeypatch.setattr(providers[0], "request_structured", respond)
    providers[1].failure = ProviderUnavailableError("Fixture stops before outline generation")
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    idea = IDEA if confirmed else IDEA.replace(ENTRY, "")
    source = client.put(url, json={**payload(project), "idea": idea, "response_language": "vi",
        "constraints": ["Thời lượng mục tiêu: 120 giây.", RULE]}).json()
    uid = str(uuid4())
    run = url + "/draft-runs/" + uid
    response = client.post(url + "/draft-runs", json={"revision": source["revision"], "request_id": uid})
    assert response.status_code == 200
    candidate = client.get(run + "/candidate").json()["project"]
    reviews = [r for r in providers[0].requests if r.stage == "evaluation"]
    assert client.get(url).json() == source
    assert not providers[2].requests
    if not confirmed:
        assert client.get(run).json()["continue_block_reason"] == "pending_turn"
        assert not reviews and not providers[1].requests
        return
    assert parts(candidate)["Ending"] == ENTRY + " " + CUE
    assert len(reviews) == 1 and ENTRY in reviews[0].input_text
    assert len(providers[1].requests) == 1
    assert json.loads(providers[1].requests[0].input_text)["story_plan"] == candidate["draft"]
