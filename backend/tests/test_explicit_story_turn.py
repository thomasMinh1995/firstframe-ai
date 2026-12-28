"""Exercise the saved candidate at the boundary before Critic and outline."""
import unicodedata

import pytest
from test_draft_runs import drafting, project_client  # noqa: F401
from test_family_story_turns import parts
from test_stream_reserved_turn import staged
from test_stream_story_transition import IDEA, PENDING, RESERVED_QUOTE, TURN, assemble
from test_stream_turn_diagnostics import automatic


def blocked(fixture, monkeypatch, turn):
    client, path, candidate, saved = automatic(fixture, monkeypatch, turn, IDEA)
    assert PENDING in parts(candidate)["Middle"]
    assert turn not in parts(candidate)["Middle"]
    assert client.get(path).json()["continue_block_reason"] == "pending_turn"
    assert saved["pending_turn_reason"] == "unverified"
    assert not any(r.stage == "evaluation" for r in fixture[1][0].requests)
    assert not fixture[1][1].requests


@pytest.mark.parametrize("turn", [
    TURN.replace("Huy", "Mẹ"), TURN.replace("dắt", "không dắt"),
    TURN.replace("thẳng", "lệch"), TURN.replace("dắt", "định dắt"),
    TURN.replace("bánh trước", "bánh sau"), TURN.replace("thẳng", "không thẳng"),
    "Huy nhìn mẹ. " + TURN.replace("Huy", "Nam"),
    "Huy dắt xe. Bánh trước lăn lệch.",
    "Huy dắt xe. Bánh trước không lăn thẳng.",
])
def test_conflicting_turn_never_reaches_critic(drafting, monkeypatch, turn):  # noqa: F811
    blocked(drafting, monkeypatch, turn)


@pytest.mark.parametrize("turn", [
    TURN, TURN.replace("đi bộ", "từ từ"), "Huy nhìn hai túi.",
    "Huy dắt xe và bánh xe lăn thẳng.", unicodedata.normalize("NFD", TURN),
    "Huy dắt xe, nhìn bánh trước.", "Huy dắt xe. Bánh trước vẫn lăn thẳng.",
    "Huy dắt xe, bánh trước lăn thẳng, hai túi không còn lắc.",
])
def test_keep_authorized_turn_or_free_detail(turn):
    assert turn in assemble(turn)[0]


def test_another_action_and_optional_rule():
    rule = "Cảnh một trên đồi, giữ chuyển biến từ chạy bộ sang đi chậm và kết quả nhịp thở đều lại."
    idea = "An chạy bộ. An chỉnh dây giày. An đi chậm, nhịp thở đều lại."
    bad = "Bình đi chậm, nhịp thở đều lại."
    kwargs = {"idea": idea, "start": "An chạy bộ.", "base": "An chỉnh dây giày."}
    assert PENDING in assemble(bad, rule=rule, **kwargs)[0]
    assert bad in assemble(bad, rule=rule.replace("giữ", "có thể giữ"), **kwargs)[0]


LINE = RESERVED_QUOTE[1:-1]


@pytest.mark.parametrize("turn", [
    RESERVED_QUOTE.replace("ăn", "đi ăn"),
    LINE.replace("ăn", "đi ăn"),
    LINE.replace("ăn ", ""),
    "Mẹ nói: " + LINE.replace("đi.", "nhé!"),
    TURN + " " + LINE.replace("với", "cùng"),
    unicodedata.normalize("NFD", LINE.replace("ăn", "đi ăn")),
])
def test_altered_line_cannot_be_a_turn(drafting, monkeypatch, turn):  # noqa: F811
    blocked(drafting, monkeypatch, turn)


def test_recover_only_exact_line_and_keep_distinct_narration():
    for line in (LINE, unicodedata.normalize("NFD", LINE)):
        _, middle, ending = staged(line)
        assert TURN in middle and ending.count(LINE) == 1
    narration = "Huy ngồi xuống nhìn hai túi quà của mẹ."
    assert narration in staged(narration)[1]
