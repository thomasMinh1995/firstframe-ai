"""Offline checks for the speaker, carried state and a shared test."""
from inspect import signature
from types import SimpleNamespace

import pytest
from test_semantic_outline_review import response, row

from app.api.schemas.projects import AuthorContext
from app.application import semantic_review as sr

PAIR = "Hai nhân vật xuất hiện là Lan và cha là ông Thành."
INTRO = "Cha của Lan là ông Thành nhìn thấy."
WORK = "Ông ngồi xuống, gỡ mép vải và chà nến lên răng khóa."
JOINT = "Hai cha con kéo thử, khóa trượt qua chỗ mắc."
IDEA = f"{INTRO} {WORK} {JOINT}"
START = "Lan nhìn chiếc túi ở phía trong cửa."
FREE = "Ông Thành gỡ mép vải ra khỏi răng khóa."
BOTH = "Ông Thành và Lan cùng nắm cần khóa và kéo thử."
END = "Ông Thành hỏi: “Con đi chưa?”."
LOCK = "Câu thoại cuối do ba nói nguyên văn “Con đi chưa?”. Cắt ngay sau câu này, Lan chưa trả lời và túi vẫn ở phía trong cửa."
TASK = "Cảnh hai là ba giúp gỡ rồi kéo thử."


def verify(*, closing=False, idea=IDEA, pair=PAIR, cast="Lan, Ông Thành", first=START,
           free=FREE, pull=BOTH, last=END, link="", extra=None, role="ba", child="Lan", father="Thành"):
    def rename(s):
        return s.replace("Lan", child).replace("Thành", father)

    context = AuthorContext(idea=rename(idea), constraints=[rename(pair)], clarifications=[], pending_questions=[])
    scenes = [SimpleNamespace(id="a", characters=child, action=rename(first)),
              SimpleNamespace(id="b", characters=rename(cast), action=rename(f"{free} {pull} {last}"))]
    rule = (LOCK if closing else TASK).replace("ba ", role + " ")
    rules = sr.requirements({"final" if closing else "2": [rename(rule)]}, 2)
    finding = row(scene=2, quote=rename(last[:-1] if closing else free),
                  extra_ids=extra if extra is not None else ["1a1" if closing else "2a2"])
    output = response([finding], [1, 2])
    before = output.model_dump()
    # Exercise the old verifier on the baseline, before it accepts author context.
    kwargs = {"context": context} if "context" in signature(sr.bind).parameters else {}
    try:
        return sr.bind(output, rules, scenes, {"a": rename(link), "b": ""}, [], **kwargs)
    finally:
        assert output.model_dump() == before


@pytest.mark.parametrize("closing", [True, False])
@pytest.mark.parametrize("role,child,father", [("ba", "Lan", "Thành"), ("bố", "Minh Anh", "Đức")])
def test_author_identifies_both_people(closing, role, child, father):
    assert not verify(closing=closing, role=role, child=child, father=father)


@pytest.mark.parametrize("closing", [True, False])
@pytest.mark.parametrize("changes", [
    dict(pair=""), dict(pair=PAIR.replace("Lan", "An")), dict(pair=PAIR.replace("Thành", "Nam")),
    dict(idea=IDEA.replace("Thành", "Nam")), dict(idea=IDEA.replace("Cha", "Chú")),
    dict(idea=IDEA + " Cha của Lan là ông Hòa."), dict(idea=""), dict(cast="Lan, Ông Nam"),
    dict(pair=PAIR + " Ba không phải ông Thành."), dict(role="mẹ"),
])
def test_never_infer_a_parent_from_generated_material(closing, changes):
    with pytest.raises(sr.UncertainReview):
        verify(closing=closing, **changes)


@pytest.mark.parametrize("changes", [
    dict(extra=[]), dict(extra=["2a1"]), dict(extra=["1a1", "2a1"]),
    dict(first="Lan nhìn ra cửa."), dict(first=START + " Lan đưa túi ra ngoài."),
    dict(link="Lan mang túi qua cửa."), dict(first="Lan định đặt túi ở phía trong cửa."),
    dict(last=END.replace("Thành", "Nam")), dict(last=END.replace("?", "!")),
    dict(last=END.replace("hỏi", "định hỏi")), dict(last=END.replace("Ông Thành", "Lan")),
])
def test_speaker_cannot_replace_state_or_verbatim_evidence(changes):
    with pytest.raises(sr.UncertainReview):
        verify(closing=True, **changes)


@pytest.mark.parametrize("changes", [
    dict(idea=IDEA.replace(JOINT, "Ông kéo thử.")), dict(idea=IDEA.replace("gỡ", "nhìn")),
    dict(idea=IDEA.replace("Hai cha con", "Hai mẹ con")), dict(idea=IDEA.replace("kéo", "định kéo")),
    dict(free=FREE.replace("Thành", "Nam")), dict(free=FREE.replace("gỡ", "chưa gỡ")),
    dict(free=FREE.replace("mép vải", "sợi dây")), dict(free=FREE.replace("khóa", "lược")),
    dict(pull=BOTH.replace("Lan", "Hoa")), dict(pull=BOTH.replace("cần khóa", "tay nắm cửa")),
    dict(pull=BOTH.replace("kéo", "định kéo")), dict(pull=BOTH.replace("Ông Thành và ", "")),
    dict(pull=BOTH.replace("kéo thử", "kéo thử nhưng không thành")),
    dict(free=BOTH, pull=FREE), dict(extra=[]), dict(extra=["2a2", "2a3"]),
])
def test_joint_test_requires_both_cited_actions_in_order(changes):
    with pytest.raises(sr.UncertainReview):
        verify(**changes)


@pytest.mark.parametrize("closing", [True, False])
def test_address_convention_is_not_a_second_identity(closing):
    pair = PAIR.replace("Lan và", "Lan đã trưởng thành và")
    pair += " Lan gọi cha là “ba”, ông xưng “ba” và gọi Lan là “con”."
    assert not verify(closing=closing, pair=pair, idea=IDEA.replace("chà nến", "chà một mẩu nến trắng"))


@pytest.mark.parametrize("ban", ["Lan không kéo thử.", "Không để hai cha con kéo thử.",
                                  "Ba không được gỡ mép vải.", "Chỉ ba kéo thử."])
def test_author_can_override_a_joint_action(ban):
    with pytest.raises(sr.UncertainReview):
        verify(pair=PAIR + " " + ban)


@pytest.mark.parametrize("role", ["Cha của Lan là chú Bình.", "Lan gọi cha là ông Hòa."])
def test_contradictory_identity_still_blocks(role):
    with pytest.raises(sr.UncertainReview):
        verify(closing=True, pair=PAIR + " " + role)
