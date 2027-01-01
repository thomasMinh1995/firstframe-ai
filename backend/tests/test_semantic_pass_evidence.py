"""Offline proof obligations even when local decisions are empty."""
from types import SimpleNamespace

import pytest
from test_semantic_outline_review import response, row

from app.application import semantic_review as sr
from app.application.ai_provider import MalformedProviderResponseError

START = "Hộp ở phía trong cửa."
JAM = "Dây còn mắc."
STOP = "Lan dừng tay."
FREE = "Hà gỡ dây."
PULL = "Hà kéo thử."
END = "Hà hỏi Lan: “Đi chưa?”."
LOCK = "Câu thoại cuối do Hà nói nguyên văn “Đi chưa?”. Cắt ngay sau câu này."
STATE = " Lan chưa trả lời và hộp vẫn ở phía trong cửa."
FIRST = [START, JAM, STOP]
LAST = ["Lan nhìn ra sân.", FREE, PULL, END]
RULES = {"final": ["Hà gỡ dây rồi kéo thử. " + LOCK, LOCK[:-1] + "," + STATE],
         "1": ["Cảnh một dừng khi Lan dừng tay vì dây mắc."],
         "2": ["Cảnh hai Hà gỡ dây rồi kéo thử."]}


def check(first=FIRST, last=LAST, changes=None, transition="", rules=RULES):
    scenes = [SimpleNamespace(id=str(n), characters="Lan, Hà", action=" ".join(lines))
              for n, lines in enumerate((first, last), 1)]
    rows = []
    for i, rule in enumerate(sr.requirements(rules, 2)):
        quote, ids = (changes or {}).get(i, [
            (END, ["2a2", "2a3"]), (END, ["1a1"]), (STOP, ["1a2"]), (PULL, ["2a2"])][i])
        rows.append(row(id=rule["id"], scene=rule["scene"], quote=quote, extra_ids=ids))
    return sr.bind(response(rows, [1, 2]), sr.requirements(rules, 2), scenes,
                   {"1": "", "2": transition}, [])


@pytest.mark.parametrize("indexes", [[0], [1], [2], [3], range(4)])
def test_real_but_irrelevant_sentence_never_proves_pass(indexes):
    with pytest.raises(sr.UncertainReview):
        check(changes={i: (START if i == 2 else LAST[0], []) for i in indexes})


def test_independent_conditions_can_share_sources():
    assert not check()


@pytest.mark.parametrize("index,quote", list(enumerate([END, END, STOP, PULL])))
def test_valid_last_sentence_alone_is_insufficient(index, quote):
    with pytest.raises(sr.UncertainReview):
        check(changes={index: (quote, [])})


@pytest.mark.parametrize("line", ["Lan gỡ dây.", "Hà gỡ nắp.", "Hà chưa gỡ dây.",
                                  "Hà định gỡ dây.", "Hà kể rằng Hà gỡ dây.", "Hà nói “Hà gỡ dây.”."])
def test_actor_object_and_performance(line):
    with pytest.raises(sr.UncertainReview):
        check(last=[LAST[0], line, PULL, END])


def test_source_order_controls_even_if_citations_are_reordered():
    with pytest.raises(sr.UncertainReview):
        check(last=[LAST[0], PULL, FREE, END],
              changes={0: (END, ["2a3", "2a2"]), 3: (PULL, ["2a3"])})


@pytest.mark.parametrize("changes", [
    {"first": FIRST + ["Lan bước tiếp."]},
    {"last": LAST + ["Lan đáp lại."]},
    {"transition": "Lan trả lời."},
    {"first": [START, "Lan đẩy hộp qua cửa.", JAM, STOP], "changes": {2: (STOP, ["1a3"])}},
])
def test_uncited_actions_can_invalidate_a_cut_or_state(changes):
    with pytest.raises(sr.UncertainReview):
        check(**changes)


@pytest.mark.parametrize("ids", [["9a2"], ["2a2", "2a2"], ["2a3"], ["1a1"]])
def test_invalid_or_out_of_scope_ids(ids):
    with pytest.raises(MalformedProviderResponseError):
        check(changes={3: (PULL, ids)})


@pytest.mark.parametrize("ending", ["Lan hỏi Hà: “Đi chưa?”.", "Hà hỏi Lan: “chưa?”.",
                                     "Hà định hỏi Lan: “Đi chưa?”."])
def test_wrong_or_unperformed_final_line(ending):
    with pytest.raises(sr.UncertainReview):
        check(last=LAST[:-1] + [ending], changes={0: (ending, ["2a2", "2a3"]), 1: (ending, ["1a1"])})


def test_prior_actions_can_span_scenes_but_numbered_rules_cannot():
    assert not check(first=[FREE, JAM, STOP], last=[PULL, END],
                     changes={0: (END, ["1a1", "2a1"])}, rules={"final": [RULES["final"][0]]})


def test_one_action_cannot_be_used_twice_in_sequence():
    sentence = "Hà gỡ dây rồi kéo thử."
    with pytest.raises(sr.UncertainReview):
        check(last=[sentence], rules={"2": ["Hà gỡ dây rồi kéo thử rồi kéo thử."]},
              changes={0: (sentence, [])})


def test_checkpoint_from_an_earlier_policy_cannot_resume():
    outline = SimpleNamespace(model_dump=lambda **kw: {})
    config = {"outline_semantic_review": sr.policy()}
    old = sr.seal(outline, {}, [], config)
    old.pop("policy")
    with pytest.raises(sr.UncertainReview):
        sr.restore(old, outline, outline, config)


@pytest.mark.parametrize("evidence", ["Lan nhìn ra sân.", FREE])
def test_unrelated_or_supportive_sentence_cannot_authorize_repair(evidence):
    scene = SimpleNamespace(id="s", characters="Lan, Hà", action=evidence)
    rules = sr.requirements({"1": [FREE]}, 1)
    result = row(quote=evidence, verdict="FAIL", reason="contradiction", fix="Sửa lại.")
    with pytest.raises(sr.UncertainReview):
        sr.bind(response([result]), rules, [scene], {"s": ""}, [])


def test_proven_contradiction_can_still_be_repaired():
    scene = SimpleNamespace(id="s", characters="Lan, Hà", action="Lan gỡ dây.")
    result = row(quote=scene.action, verdict="FAIL", reason="contradiction", fix="Đổi người.")
    failures = sr.bind(response([result]), sr.requirements({"1": [FREE]}, 1), [scene], {"s": ""}, [])
    assert failures[0][1].quote == scene.action


@pytest.mark.parametrize("line", ["Hà gỡ dây rồi Lan kéo thử.", "Hà gỡ dây rồi Lan nhìn ra sân rồi kéo thử."])
def test_do_not_inherit_actor_past_a_subject_change(line):
    with pytest.raises(sr.UncertainReview):
        check(last=[line], rules={"2": ["Hà gỡ dây rồi kéo thử."]}, changes={0: (line, [])})


def test_same_sentence_can_supply_distinct_beats():
    line = "Hà gỡ dây rồi kéo thử."
    assert not check(last=[line], rules={"2": [line]}, changes={0: (line, [])})


def test_displacement_in_a_transition_breaks_state():
    scenes = [SimpleNamespace(id="s", action=START), SimpleNamespace(id="e", action=END)]
    rules = sr.requirements({"final": [LOCK[:-1] + "," + STATE]}, 2)
    result = row(scene=2, quote=END, extra_ids=["1a1"])
    with pytest.raises(sr.UncertainReview):
        sr.bind(response([result], [1, 2]), rules, scenes, {"s": "Lan mang hộp ra ngoài."}, [])


def test_opposite_verb_on_another_object_is_not_a_violation():
    scene = SimpleNamespace(id="s", action="Hà đóng cửa.")
    result = row(quote=scene.action, verdict="FAIL", reason="contradiction", fix="Sửa lại.")
    with pytest.raises(sr.UncertainReview):
        sr.bind(response([result]), sr.requirements({"1": ["Hà mở hộp."]}, 1), [scene], {}, [])


def test_an_explicit_scene_boundary_still_applies_before_a_locked_ending():
    with pytest.raises(MalformedProviderResponseError):
        check(first=[FREE], last=[PULL, END], changes={0: (END, ["1a1", "2a1"])},
              rules={"2": ["Cảnh hai Hà gỡ dây rồi kéo thử. " + LOCK]})


def test_stop_accepts_a_more_specific_observed_cause():
    assert not check(first=[START, "Dây vẫn mắc vào quai túi.", STOP])


def test_state_outside_a_dialogue_rule_is_checked_through_the_cut():
    text = "Hộp vẫn ở phía trong cửa."
    with pytest.raises(sr.UncertainReview):
        check(last=[text, "Hà đẩy hộp qua cửa."], rules={"2": [text]}, changes={0: (text, [])})


def test_same_sentence_precondition_needs_evidence():
    rule = "Sau khi Hà gỡ dây, Hà hỏi Lan: “Đi chưa?”. Cắt ngay sau câu hỏi."
    with pytest.raises(sr.UncertainReview):
        check(last=[END], rules={"final": [rule]}, changes={0: (END, [])})
    assert not check(last=[FREE, END], rules={"final": [rule]}, changes={0: (END, ["2a1"])})


def test_creative_intent_after_cut_is_context():
    rule = LOCK + " Điều tôi muốn người xem cảm nhận là tình thân."
    assert not check(last=[END], rules={"final": [rule]}, changes={0: (END, [])})
