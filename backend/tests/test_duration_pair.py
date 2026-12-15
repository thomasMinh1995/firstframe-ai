from test_scene_development import basket, develop
from test_scene_dialogue_timing import deliver, scene, spoken


def test_missing_previous_failure_loses_a_valid_reply():
    p = basket(0)
    p.source_screenplay.source_outline.scenes[0].action = "Lan thử luồn nan tre. Nan bị kẹt. Lan dừng tay."
    blocks, data = develop(p, ["", "Lan mím môi.", "Lan nhìn nan tre."])
    assert blocks[-1] == "Lan nhìn nan tre. Lan dừng tay."
    q = scene()
    q.source_screenplay.scenes[0].blocks[0].text = " ".join(blocks)
    line = ("Lan", "Con luồn mãi không được.")
    end, _, _ = deliver(q, [(1, *line)])
    assert spoken(end) == [line]


def test_no_reaction_anticipating_locked_obstruction():
    p = basket(0)
    p.source_screenplay.source_outline.scenes[0].action = "Lan thử luồn nan tre. Nan bị kẹt. Lan dừng tay."
    blocks, data = develop(p, ["", "Lan nhìn chỗ nan bị kẹt.", "Lan nhìn nan tre."])
    assert blocks == ["Lan thử luồn nan tre.", "Nan bị kẹt.", "Lan nhìn nan tre. Lan dừng tay."]
