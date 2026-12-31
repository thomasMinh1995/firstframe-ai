"""Evidence for two numbered labels must come from the reviewed draft."""
import pytest
from test_gemini_feedback_references import evaluate

from app.application.review_failure import ReviewEvidenceError


def pair(note, row, idea, a, b, middle):
    note["observation"] = 'Bị lặp (Card 1 có "Mai mở hộp.", Card 3 lặp lại “mở hộp lần nữa”).'
    row.update(supporting_card_ids=[middle, b, a], draft_reason='Lặp "mở hộp" ở Card 1 và Card 3.')


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("language", ["vi", "en"])
def test_label_and_quote_select_the_same_pair_regardless_of_support_order(language, reverse):
    def change(note, *args):
        pair(note, *args)
        if language == "en":
            note["observation"] = 'Card 1 has "Mai opens the box." and Card 3 repeats “opens the box again”.'

    note, _, main, other = evaluate(change=change, reverse=reverse, language=language)
    assert [(t.target_id, t.quote) for t in note.targets] == [(c["id"], c["text"]) for c in (main, other)]
    assert "Card " not in note.observation
    if language == "vi":
        assert '"Mai mở hộp."' in note.observation and '“mở hộp lần nữa”' in note.observation
        assert ("đoạn sau đó" if reverse else "đoạn trước đó") in note.observation
    else:
        assert ("later passage" if reverse else "earlier passage") in note.observation


@pytest.mark.parametrize("damage", [
    "wrong_label", "wrong_quote", "ambiguous_quote", "wrong_reason", "quoted_reason", "absent",
    "only_main", "unrelated", "explicit_conflict", "third", "suffix", "unsafe", "wrong_decision",
    "quoted_label", "mixed_reason", "advice_label", "wrong_main", "scene_limit",
])
def test_dont_infer_a_card_from_a_partial_or_conflicting_pair(damage):
    def change(note, row, idea, a, b, middle):
        pair(note, row, idea, a, b, middle)
        obs = note["observation"]
        if damage == "wrong_label":
            note["observation"] = obs.replace("Card 1", "Card 2")
        elif damage == "wrong_quote":
            note["observation"] = obs.replace("Mai mở hộp.", "Mai lấy chìa khóa.")
        elif damage == "ambiguous_quote":
            note["observation"] = obs.replace("mở hộp lần nữa", "Mai mở hộp")
        elif damage == "wrong_reason":
            row["draft_reason"] = "Card 2 và Card 3."
        elif damage == "quoted_reason":
            row["draft_reason"] = "Cô đọc ‘Card 1 và Card 3’."
        elif damage == "absent":
            row["supporting_card_ids"] = [middle, a]
        elif damage == "only_main":
            note["observation"] = 'Card 3 lặp “Mai mở hộp.”'
        elif damage == "unrelated":
            note["observation"] = obs.replace("Card 3 lặp lại", "Card 3 nói về người khác rồi dẫn")
        elif damage == "explicit_conflict":
            note["related_source"] = "first_support"
        elif damage == "third":
            note["observation"] += " Còn Card 2."
        elif damage == "suffix":
            note["observation"] = obs.replace("Card 1", "Card 1-x")
        elif damage == "quoted_label":
            note["observation"] = obs.replace('Card 1 có "Mai mở hộp."', '"Card 1 có Mai mở hộp."')
        elif damage == "mixed_reason":
            row["draft_reason"] += f" Và {middle}."
        elif damage == "advice_label":
            note["suggestion"] += " Xem Card 2."
        elif damage == "wrong_main":
            row["draft_quote"] = {"card_id": middle}
        elif damage == "scene_limit":
            note["observation"] += " Mỗi thẻ là một cảnh."
        elif damage == "unsafe":
            row["suggestion_comparison"] = "mismatch"
        else:
            row["draft_reason"], idea["draft_reason"] = "Không khớp.", row["draft_reason"]

    with pytest.raises(ReviewEvidenceError):
        evaluate(change=change)
