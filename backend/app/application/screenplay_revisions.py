"""Resolve explicit scope; never guess a structural change or promote unverified feedback."""
import re
import unicodedata
from fastapi import HTTPException
from app.api.error_codes import CodedError
from app.application.generated_language import bilingual_ai_enabled
from app.application.screenplay_review import review_sources

def validate_note(review, note):
    canonical = {s.id:s for s in review_sources(review)}
    refs = []
    for e in note.evidence:
        source = next((s for s in review.sources if s.id == e.source_id), None)
        expected = canonical.get(e.source_id)
        if source is None or expected is None or source != expected or not e.quote.strip() or e.quote not in source.text:
            return False
        refs.append(source)
    return any(s.category == "screenplay" and s.scene_id == review.target_scene_id and s.field == "text" for s in refs) and (note.kind != "intent_mismatch" or any(s.category == "author_choice" for s in refs))


# Keep the distinction between "cảnh" (scene) and "cánh" (petal, wing, door)
# before folding accents. Only the routing copy is normalized.
_ORDINALS = "nhat hai ba bon nam sau bay tam chin muoi".split()
_ORDINAL_WORD = "(?:" + "|".join(_ORDINALS) + ")"


def _scope_text(instructions, scene_count):
    text = " ".join(unicodedata.normalize("NFC", instructions.casefold()).split())
    # Resolve boundaries before "cuối", "cười" and "cưới" all become "cuoi".
    text = re.sub(r"\b(?:(?:cảnh|canh) (?:đầu|dau)(?: tiên| tien)?|first scene)\b", "scene 1", text)
    text = re.sub(r"\b(?:(?:cảnh|canh) (?:cuối|cuoi)(?: cùng| cung)?|last scene)\b", f"scene {scene_count}", text)
    text = re.sub(r"\b(?:cánh|cành|cạnh|dùng)\b", "_", text)
    text = re.sub(r"\bcảnh(?=\b|\d)", "scene", text)
    text = "".join(c for c in unicodedata.normalize("NFD", text.replace("đ", "d"))
                   if unicodedata.category(c) != "Mn")
    text = re.sub(r"\bcanh (?=(?:hoa|chim|tay|cua|buom|quat|dong|rung)\b)", "_ ", text)
    text = re.sub(r"\b(?:canh|scenes?)(?=\b|\d)", "scene", text)
    text = re.sub(rf"\bscene thu ({_ORDINAL_WORD})\b(?! (?:mot|{_ORDINAL_WORD})\b)",
                  lambda m: f"scene {_ORDINALS.index(m[1]) + 1}", text)
    return text.replace("’", "'")


_STRUCTURE = (
    r"(?:them|chen|tao|bo sung|bo|xoa|tach|gop|dao|chuyen cho|doi cho) (?:them )?(?:(?:mot|hai|nhieu|\d+) )?scene"
    r"|(?:add|insert|remove|delete|split|merge|move) (?:(?:a|an|the|another|one|two|\d+) )?(?:new )?scene"
    r"|(?:thay doi|doi|thay|sua|viet lai) (?:cau truc|ket thuc|ket(?! (?:qua|noi|hop|cau)\b))"
    r"|(?:change|changing|rewrite) (?:the )?(?:ending|structure|order of (?:the )?scene)"
    r"|(?:(?:thay doi|doi|dao) thu tu|sap xep lai|reorder)"
    r"(?! (?:(?:cac|hai|nhung|the|\d+) )?(?:cau|loi|doan|khoi|dong|dialogue|lines|blocks)\b)"
    r"|(?:tat ca|toan bo|ca hai|nhieu|all|both) (?:cac )?scene|toan bo kich ban|entire screenplay"
)
_NUMBER = r"(?:#\s*|(?:so|thu|number) )?(-?\d+)\b"
_REFERENCE = r"\bscene\s*" + _NUMBER
_PAIR = re.compile(_REFERENCE + r"\s*(va|and|den|toi|to|through|hoac|hay|or|[,/&–—-])\s*(?:scene\s*)?" + _NUMBER)
_NEGATION = r"\b(?:khong|dung|tranh|don't|do not|never|without) (?:can |duoc |nen |hay )?"
_EXCLUDED = re.compile(_NEGATION + r"(?:sua|doi|thay doi|dong vao|dung vao|phai|edit|change) " + _REFERENCE)
_PROTECTED = re.compile(_NEGATION + rf"(?:{_STRUCTURE})\b(?: (?:cua |o |in |of )?scene)?(?:\s*{_NUMBER})?")


def resolve_target(project, instructions, selected_scene_id=None):
    def clarify(code, message):
        return {"kind": "clarify", "code": code, "message": message, "scene_id": None, "affected_scene_ids": []}

    script = project.screenplay
    if script is None:
        return clarify("no_script", "Hãy mở một bản kịch bản trước.")
    ids = [scene.id for scene in script.scenes]
    if selected_scene_id is not None and selected_scene_id not in ids:
        return clarify("select", "Bạn muốn sửa cảnh nào?")

    # Keep the positive part of mixed commands, e.g. "don't change the ending, add a scene".
    text = _PROTECTED.sub(" ", _scope_text(instructions, len(ids)))
    excluded = {int(n) for n in _EXCLUDED.findall(text)}
    text = _EXCLUDED.sub(" ", text)
    pair = _PAIR.search(text)
    if pair and pair[2] in ("hoac", "hay", "or", "/"):
        return clarify("multiple", "Hãy chọn một cảnh để sửa.")
    if re.search(rf"\b(?:{_STRUCTURE})\b", text) or (pair and int(pair[1]) != int(pair[3])):
        return {"kind": "candidate", "code": "structure", "scene_id": None, "affected_scene_ids": ids,
                "message": "Yêu cầu có thể ảnh hưởng nhiều cảnh. Hãy tạo bản nháp riêng để xem trước."}

    if re.search(r"\bscene (?:khac|do|kia|nao|truoc|sau|ke tiep|tiep theo)\b"
                 r"|\b(?:another|that|next|previous) scene\b|\bscene (?:thu|so|number)\b(?! \d)"
                 r"|\bscene\s*(?:(?:thu|so|number) )?\d+(?:[a-z]|\.\d)", text):
        return clarify("select", "Bạn muốn sửa cảnh nào?")
    numbers = {int(n) for n in re.findall(_REFERENCE, text)}
    if len(numbers) > 1:
        return clarify("multiple", "Hãy chọn một cảnh để sửa.")
    target = selected_scene_id
    if numbers:
        number = numbers.pop()
        if not 1 <= number <= len(ids):
            return clarify("out_of_range", "Số cảnh không có trong bản này. Hãy chọn lại.")
        # A preview can suggest another scene. Submission still requires its exact ID.
        target = ids[number - 1]
    if target is None or (excluded and ids.index(target) + 1 in excluded):
        return clarify("select", "Bạn muốn sửa cảnh nào?")
    return {"kind": "scene", "scene_id": target, "affected_scene_ids": [target],
            "message": "Chỉ cảnh đã nêu bị thay, các cảnh khác được giữ nguyên."}


def _revision_evidence(request, target, review, note):
    # Only use the saved, canonical snapshot checked by validate_note.
    sources = {s.id: s for s in review.sources}
    blocks = {b.id: b for b in target.blocks}
    rows = []
    for ref in note.evidence:
        source = sources[ref.source_id]
        row = ref.model_dump()
        if source.category == "screenplay" and source.scene_id == target.id and source.field == "text":
            block = blocks.get(source.block_id)
            if not block or block.text != source.text:
                raise CodedError(409, "revision_stale", "Phần đã trích khác bản đang viết.")
            row.update(block_id=block.id, speaker=block.speaker)
        rows.append(row)
    if request.scope == "blocks" and {r["block_id"] for r in rows if "block_id" in r} != set(request.block_ids):
        raise CodedError(409, "revision_stale", "Hãy chọn đúng các khối được trích trong nhận xét.")
    return rows


def validate_request(project, request) -> tuple[str, list[dict[str, str]] | None]:
    """Return the prompt and its checked citations. Persist only the original command."""
    resolved = resolve_target(project, request.instructions, request.target_scene_id)
    if resolved["kind"] != "scene":
        raise CodedError(422, "revision_target", resolved["message"])
    if resolved["scene_id"] != request.target_scene_id:
        raise CodedError(422, "revision_target", "Cảnh trong yêu cầu khác cảnh đã chọn. Hãy xác nhận lại cảnh đích.")
    target = next(s for s in project.screenplay.scenes if s.id == request.target_scene_id)
    if request.dialogue_only and (request.scope != 'blocks' or not request.block_ids
            or not set(request.block_ids) <= {b.id for b in target.blocks if b.kind == 'dialogue'}):
        raise CodedError(422, 'revision_dialogue', 'Hãy chọn các khối thoại trong cảnh đích.')
    if (request.scope == 'blocks' and (not request.block_ids or len(set(request.block_ids)) != len(request.block_ids)
        or not set(request.block_ids) <= {b.id for b in target.blocks})) or (request.scope == 'scene' and request.block_ids):
        raise CodedError(422, 'revision_blocks', 'Phạm vi khối không khớp cảnh đã chọn.')
    if bool(request.review_id) != bool(request.note_id):
        raise HTTPException(422, 'Cần cả ID lượt góp ý và ID nhận xét.')
    if request.review_id:
        review = next((r for r in project.screenplay_reviews if r.id == request.review_id), None)
        note = next((n for n in review.notes if n.id == request.note_id), None) if review else None
        if review is None or note is None or review.id not in project.current_screenplay_review_ids or review.target_scene_id != target.id or not validate_note(review,note):
            raise CodedError(409, 'revision_stale', 'Góp ý không còn khớp nguồn hoặc chưa đủ bằng chứng để nối thành phương án sửa.')
        title = "Gợi ý để tác giả cân nhắc (không phải kết luận bắt buộc):"
        evidence = None
        if bilingual_ai_enabled():
            evidence = _revision_evidence(request, target, review, note)
            if project.writing_targets.screenplay == "en":
                title = "Optional review feedback for the author to consider:"
        return "\n".join([request.instructions, title, note.observation, note.suggestion]), evidence
    return request.instructions, None
