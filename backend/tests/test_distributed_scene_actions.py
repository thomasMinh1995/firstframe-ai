"""Count the objects acted upon, not the noises made by a tool."""
import pytest
from test_author_action_sequence import brief
from test_outline_action_sequence import pair

from app.application.author_sequence import author_order, plan_order_problem
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_sequence import sequence_problem

EACH = "Ba cầm hai tấm vé giấy màu đỏ cam lên. Tiếng “tách, tách” vang khi ba bấm một lỗ tròn nhỏ trên mỗi tấm vé."
PAIR = 'Ba đưa một tấm vé lên, bấm một tiếng "tách" dứt khoát, rồi tiếp tục bấm tấm vé thứ hai.'
ORDER = author_order({"2": ["Ba bước vào, bấm hai tấm vé rồi ngồi xuống khi màn ảnh sáng lên."]})


def problem(line):
    return sequence_problem(ORDER, 2, f"Ba bước vào. {line} Ba ngồi xuống khi màn ảnh sáng lên.", ["Linh", "Ba"])


@pytest.mark.parametrize("line", [
    EACH, EACH.replace("vang khi ba", "vang lên giữa không gian yên ắng khi ba tỉ mỉ"),
    "Ba lấy 2 vé. Ông đục lỗ trên từng tấm vé.",
    "Ba cầm hai vé và bấm mỗi vé.", PAIR,
    "Ba bấm tấm vé thứ nhất rồi bấm tấm vé thứ hai.",
    "Ba bấm một tấm vé, sau đó dập tấm vé thứ hai.",
])
def test_complete_distribution_is_one_action(line):
    assert problem(line) is None
    assert not outline_cut_problem(brief(), pair(second=f"Ba bước vào. {line} Ba ngồi xuống."))
    assert "Cảnh 1" in outline_cut_problem(brief(), pair(first=line))


@pytest.mark.parametrize("line", [
    EACH.replace("ba bấm", "ba không hề bấm"),
    EACH.replace("hai", "ba"), EACH.replace("hai", "một"), EACH.split(". ")[1],
    EACH.replace("ba bấm", "Linh bấm"), EACH.replace("ba bấm", "ba không bấm"),
    EACH.replace("ba bấm", "ba nhớ cảnh bấm"), EACH.replace("mỗi tấm vé", "mỗi tờ giấy"),
    "Ba cầm hai vé. Linh lấy vé. Ba bấm từng vé.",
    "Ba cầm hai vé. Ba cầm hai tấm thẻ. Ba bấm từng vé.",
    "Ba cầm hai vé. Ba đưa tấm vé thứ nhất lên rồi bấm tấm vé thứ hai.",
    "Ba chỉ bấm tấm vé thứ hai.", "Ba cầm hai vé. Ba bấm tấm vé thứ nhất.",
    "Ba cầm hai vé. Ba bấm một vé rồi bấm lại vé thứ nhất.",
    "Ba cầm hai vé. Ba nghe tiếng bấm một lỗ trên mỗi vé.",
    PAIR.replace("thứ hai", "thứ nhất"), PAIR.replace("thứ hai", "thứ ba"),
    PAIR.replace("tiếp tục", "Linh"), PAIR.replace("tiếp tục", "không"),
    PAIR.replace("tấm vé lên", "tờ giấy lên"), PAIR + " Ba bấm hai vé nữa.",
    "Ba cầm hai vé. Ba nói “Ba bấm mỗi vé.”",
])
def test_no_inferred_completion(line):
    assert problem(line)


def test_other_subject_prop_and_quantity():
    order = author_order({"2": ["An bước vào, mở ba chiếc hộp rồi ngồi xuống."]})
    text = "An đi vào. An lấy ba chiếc hộp. An mở từng hộp rồi ngồi."
    assert not sequence_problem(order, 2, text, ["An", "Lan"])
    assert sequence_problem(order, 2, text.replace("ba chiếc", "hai chiếc"), ["An", "Lan"])


def test_plan_can_show_two_distinct_parts():
    from types import SimpleNamespace
    sections = [SimpleNamespace(title="Ending", content=f"Ba bước vào. {PAIR} Ba ngồi xuống.")]
    assert not plan_order_problem(ORDER, sections)
