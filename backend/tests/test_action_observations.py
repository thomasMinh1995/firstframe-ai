"""Derive beats from unchanged scenes. Metadata is never a performance."""
import unicodedata
from types import SimpleNamespace

import pytest


def actions(text, *, cast="Lệ, Tú", index=2, **kwargs):
    from app.application.scene_evidence import observations

    scene = SimpleNamespace(characters=cast, action=text, goal="Lệ đặt ấm xuống.", title="Lệ buông tay.",
                            transition=text if kwargs.get("field") == "transition" else "")
    return observations(scene, index, **kwargs)


@pytest.mark.parametrize("form", ["NFC", "NFD"])
def test_bound_spans_roles_and_state_survive_different_normalizations(form):
    text = unicodedata.normalize(form, "Lệ nhìn Tú, rồi nhấc ấm lên và hạ nó xuống bàn. Tú cầm cốc.")
    first, place, last = actions(text)
    assert first.actors == place.actors == ("lệ",)
    assert last.actors == ("tú",)
    assert first.item == place.item == "ấm" and last.item == "cốc"
    assert actions("Lệ nhấc ấm rồi đẩy nó đi.")[-1].item == "ấm"
    assert place.destination == "xuống bàn"
    assert first.after == place.before == "lifted" and place.after == "placed"
    assert first.offset < place.offset < last.offset
    assert place.source.scene == 2 and place.source.source_ref == "action"
    for beat in (first, place, last):
        assert beat.source.original(text) == beat.source.text
        assert text[beat.offset:].startswith(unicodedata.normalize(form, beat.verb))
        with pytest.raises(ValueError):
            beat.source.original(text + " ")


@pytest.mark.parametrize("connector", ["trong khi", "trong lúc"])
def test_parallel_actions_have_their_own_subjects_and_block_locators(connector):
    text = f"Lệ giữ bình {connector} Tú đặt ly trước cô."
    a, b = actions(text, block="block-key")
    assert a.actors == ("lệ",) and a.item == "bình"
    assert b.actors == ("tú",) and b.item == "ly" and b.link == "parallel"
    assert a.source.blocks == b.source.blocks == ("block-key",)
    assert b.destination == "trước cô"
    x, y = actions("Lệ và Tú cùng nâng bàn rồi đặt xuống nền.")
    assert x.actors == y.actors == ("lệ", "tú")
    assert y.link == "then" and y.item == "bàn"


@pytest.mark.parametrize("prefix,mode", [
    ("đang", "ongoing"), ("chưa", "negative"), ("không", "negative"),
    ("muốn", "intention"), ("định", "intention"), ("để", "purpose"),
    ("kể đã", "reported"), ("nói rằng sẽ", "reported"), ("đã", "performed"),
])
def test_non_performances_do_not_change_state(prefix, mode):
    beat, = actions(f"Lệ {prefix} đặt ấm trước Tú.")
    assert beat.mode == mode
    assert beat.after == ("placed" if mode == "performed" else None)


def test_a_release_is_not_evidence_of_a_separate_completed_action():
    carry, release, state = actions("Lệ đưa ấm vừa pha về phía Tú. Lệ buông tay khỏi ấm đã đặt trước Tú.")
    assert carry.item == "ấm" and carry.destination == "về phía tú"
    assert release.item == "ấm" and release.after == "released"
    assert state.mode == "state" and state.after is None
    assert not actions('Lệ nói “Tú đặt ấm trước mẹ.”')
    assert not actions("Hai người nhìn nhau.")


@pytest.mark.parametrize("cast,actor", [("Lệ", ("lệ",)), ("Lệ, Tú", ())])
def test_pronoun_requires_unambiguous_reference(cast, actor):
    first, second = actions("Lệ cầm cốc. Cô đặt cốc lên kệ.", cast=cast)
    assert first.actors == ("lệ",) and second.actors == actor
    assert (second.after is not None) == bool(actor)


def test_names_used_as_objects_are_not_the_performer_and_dialogue_stays_separate():
    a, b = actions("Lệ nhìn sang Tú rồi đặt cốc lên bàn, Tú nhấc ấm.")
    assert a.actors == ("lệ",) and b.actors == ("tú",)
    assert not actions("Lệ đặt cốc lên bàn.", field="dialogue")
    assert not actions("Lệ đặt cốc lên bàn.", field="goal")
    a, = actions("Lệ đặt cốc lên bàn.", field="transition")
    assert a.source.source_ref == "transition" and a.after is None


def test_lexical_variant_and_absence_are_different_from_proof():
    a, b = actions("Tú nâng ghế rồi đặt ghế xuống, Lệ nhìn.")
    assert a.after == b.before == "lifted"
    assert b.destination == "xuống"
    c, = actions("Tú hạ ghế xuống một chút.")
    assert c.after is None
    x, = actions("Người lạ đặt ấm xuống.")
    assert x.after is None and not x.actors


def test_heard_or_observed_action_does_not_belong_to_the_observer():
    beat, = actions("Lệ nhìn Tú đặt cốc xuống.")
    assert beat.actors != ("lệ",) and not beat.after
    beat, = actions("Tú nhìn Lệ và hạ ấm xuống.")
    assert beat.actors == ("tú",) and beat.after == "placed"


def test_a_name_or_item_cannot_trigger_an_action_by_itself():
    a, = actions("Hạ nhìn cốc rồi hạ ấm xuống.", cast="Hạ, Lệ")
    assert a.actors == ("hạ",) and a.verb == "hạ"
    a, = actions("Lệ mở cửa trước khi Tú vào.")
    assert a.item == "cửa" and not a.destination
    a, b = actions("Tú nâng ấm sau khi Lệ cầm cốc.")
    assert b.link == "after" and b.actors == ("lệ",)


def test_old_scene_without_transition_does_not_gain_one_from_another_field():
    from app.application.scene_evidence import observations

    s = SimpleNamespace(characters="Tú", action="Tú hạ ấm.")
    assert not observations(s, 1, field="transition")
    assert not observations(s, 1, field="title")


@pytest.mark.parametrize("name", ["Bảo", "Định", "Nhớ", "Hạ"])
def test_names_are_not_reporting_words_or_plans(name):
    first, = actions(f"{name} đưa bình sang trái.", cast=name)
    assert first.after == "moving" and first.actors == (name.casefold(),)


def test_an_attempt_does_not_establish_arrival_and_a_question_is_not_evidence():
    first, = actions("Tú định nâng ấm qua rào.")
    assert first.after is None and first.mode == "intention"
    beat, = actions("Tú đặt ấm trước cửa?")
    assert not beat.after
    first, goal = actions("Tú đỡ ấm để đặt xuống ghế.")
    assert first.after == "held" and goal.mode == "purpose" and not goal.after


def test_multiple_actors_do_not_leak_over_conjunctions():
    first, second, last = actions("Lệ đỡ ấm, Tú mở nắp rồi đặt nắp xuống bàn.")
    assert [a.actors for a in (first, second, last)] == [("lệ",), ("tú",), ("tú",)]
    assert [a.item for a in (first, second, last)] == ["ấm", "nắp", "nắp"]


@pytest.mark.parametrize("lead", [
    "Lệ nhìn Tú nhẹ nhàng", "Lệ thấy Tú cúi xuống", "Lệ nhìn Tú, người khách",
    "Lệ liếc ra cửa rồi thấy Tú khẽ", "Lệ nhìn Tú, cô ấy", "Lệ nhìn người khách khẽ",
])
def test_an_intervening_gesture_cannot_assign_another_performers_action(lead):
    beat, = actions(lead + " đặt ấm xuống.")
    assert not beat.actors and not beat.after


@pytest.mark.parametrize("lead", [
    "Lệ không nói gì rồi", "Lệ nói xong rồi", "Lệ không ngoái lại,",
    "Lệ nhìn Tú rồi", "Lệ hỏi xong, Tú", "Lệ không nhìn Tú nhưng vẫn",
])
def test_a_finished_gesture_does_not_negate_or_report_an_independent_action(lead):
    beat, = actions(lead + " đặt ấm đó ngay trước cửa.")
    assert beat.actors == (("tú",) if lead.endswith("Tú") else ("lệ",))
    assert beat.after == "placed" and beat.item == "ấm" and beat.destination == "trước cửa"


@pytest.mark.parametrize("lead", [
    "Lệ nói rằng Tú sẽ", "Lệ nhìn Tú rồi không", "Lệ nhìn Tú để",
    "Lệ định nhấc ấm rồi", "Lệ nói sẽ nhấc ấm và", "Lệ kể rằng Tú nhấc ấm rồi",
])
def test_the_second_action_of_a_report_or_plan_does_not_prove_performance(lead):
    assert not actions(lead + " đặt ấm xuống.")[-1].after


def test_titles_do_not_split_a_joint_subject():
    beat, = actions("Lệ và ông Tú cùng nâng ấm lên.", cast="Lệ, Ông Tú")
    assert beat.actors == ("lệ", "ông tú")


@pytest.mark.parametrize("text,actor", [
    ("Thu bật cười khi thấy Bình mở hộp.", ()),
    ("Thu mở hộp ra.", ("thu",)),
    ("Thu nhìn Bình rồi mở hộp ra.", ("thu",)),
    ("Thu bật cười khi Bình mở hộp.", ("bình",)),
])
def test_watchers_do_not_claim_an_opening_or_change_its_object(text, actor):
    beat, = actions(text, cast="Thu, Bình")
    assert beat.item == "hộp" and beat.actors == actor
    assert beat.after == ("opened" if actor else None)


def test_a_missing_character_listing_does_not_make_the_watcher_the_performer():
    beat, = actions("Thu bật cười khi thấy Bình mở hộp.", cast="Thu")
    assert not beat.after


@pytest.mark.parametrize("modifier", ["đã đóng", "vừa mở", "đã được đóng", "đã đặt trước cửa"])
def test_an_item_modifier_cannot_break_or_prove_a_subsequent_action(modifier):
    lift, state, put = actions(f"Lệ nhấc hộp {modifier} và đặt nó trước Tú.")
    assert state.mode == "state" and not state.after
    assert lift.item == put.item == "hộp" and lift.actors == put.actors == ("lệ",)
    assert put.before == "lifted" and put.after == "placed"
    _, state, other = actions(f"Lệ nhấc hộp {modifier} và Tú đặt hộp trước Lệ.")
    assert other.actors == ("tú",)


def test_a_standalone_past_action_still_counts():
    lift, put = actions("Lệ đã nhấc hộp và đã đặt hộp trước Tú.")
    assert lift.after == "lifted" and put.after == "placed"


@pytest.mark.parametrize("lead,ok", [
    ("Hà gấp khăn rồi nhìn tay bố vẫn giữ quai.", True), ("Hà cúi xuống, quan sát tay ông Vinh trên quai.", True),
    ("Hà lau kính và nhận ra bố còn giữ tay trên quai.", True), ("Hà nhìn bàn tay bố.", True),
    ("Hà gấp khăn, Tú quay sang rồi nhìn tay bố trên quai.", False),
    ("Hà nhờ Tú gấp khăn rồi nhìn tay bố trên quai.", False), ("Hà đứng lên để nhìn tay bố.", False),
    ("Hà định cúi xuống rồi nhìn tay bố.", False), ("Hà gấp khăn và chưa nhìn tay bố.", False),
    ("Hà kể “Hà nhìn tay bố trên quai”.", False), ("Hà nhìn tay bố trên nắp.", False),
    ("Hà nhìn “tay bố trên quai”.", False), ("Hà gấp khăn rồi thấy bố vẫn giữ tay trên quai.", True),
    ("Hà đứng dậy, sau đó nhìn quai trong tay của bố.", True), ("Hà nhìn tay bố trên quai?", False),
    ("Hà sắp gấp khăn rồi nhìn tay bố.", False), ("Hà gấp khăn rồi đưa mắt nhìn tay bố.", True),
    ("Hà gấp khăn rồi nhìn quai trong tay của bố rồi dời ghế.", True),
    ("Hà gấp khăn rồi nhìn tay Tú trên quai.", False), ("Hà nhìn bố rồi Tú giữ quai.", False),
    ("Hà cầm quai rồi nhìn bố.", False), ("Hà dời ghế rồi nhìn tay bố trên quai.", False),
])
def test_a_preceding_gesture_keeps_only_the_observers_own_evidence(lead, ok):
    from app.application.scene_evidence import dependency_problem

    rules = {"1": ["Cảnh một kết khi ông Vinh dừng dịch giỏ và giữ tay trên quai."],
             "2": ["Hà thấy bố vẫn giữ tay trên quai.", "Cảnh hai, Hà dời ghế rồi đẩy bàn sang trái."]}
    move = "" if "dời ghế" in lead else " Hà dời ghế."
    row = SimpleNamespace(action=lead + move + " Hà đẩy bàn sang trái.", characters="Hà, Ông Vinh, Tú")
    issue = dependency_problem([SimpleNamespace(action="Ông Vinh chờ."), row], rules, target=2)
    assert (issue is None) == ok
    if not ok:
        assert "Thiếu nhịp nhận ra" in issue


@pytest.mark.parametrize("lead,actor", [
    ("Quân mỉm cười trong lúc Hải", ("hải",)), ("Quân và Hải mỉm cười, Quân", ("quân",)),
    ("Quân chờ Hải", ()), ("Quân ra hiệu cho Hải", ()), ("Quân cố", ()),
])
def test_only_the_actual_subject_can_complete_the_placement(lead, actor):
    suffix = " nhưng không thành" if lead.endswith("cố") else ""
    beat, = actions(f"{lead} đặt cốc trà trước Đào{suffix}.", cast="Quân, Hải, Đào")
    assert (beat.actors if beat.after else ()) == actor
    if suffix:
        assert beat.mode != "performed"
