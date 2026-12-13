"""Give a timed, locked scene room to develop without changing its approved actions."""
import re

from app.application.review_opposition import contains, normalized
from app.application.screenplay_composition import sentences


DIRECTION = (
    "Viết để diễn liên tục trong target_scene_seconds. Mỗi phần tử lead_ins nằm NGAY TRƯỚC action "
    "cùng chỉ số trong approved_beats. Đủ một chuỗi mỗi phần tử, kể cả chuỗi rỗng. "
    "Đầu cảnh tiếp từ entry_state, làm hiện rõ trở ngại. Ở thân, cho thấy nhân vật nhận ra điều gì "
    "ở động tác vừa xong của người kia và đổi cách mình phản ứng, trước khi làm việc kế tiếp. "
    "Để một chi tiết từ đầu làm cho câu hoặc hình ảnh kết có nghĩa mới. "
    "seconds đã tính cả action. Dùng reaction_slots làm số câu diễn được khoảng 4 giây mỗi câu. "
    "Tách từng cử chỉ thành câu độc lập, chấm hết. Đúng tên trong before_cast làm chủ ngữ mỗi câu. "
    "Dùng tên đầy đủ khi nhắc người khác. Đổi người chủ động khi cả hai có mặt. "
    "Mở bằng động từ cụ thể như nhìn, siết, day, hít, chờ, lắng nghe, mím, ngước, xoa, nghiêng. "
    "Thể hiện qua ánh mắt, hơi thở, bàn tay hoặc âm thanh từ việc vừa xảy ra. Không kể lại hoặc làm "
    "trước action, báo kết quả, viết thoại, tả ý nghĩ, thêm sự kiện, đồ vật hay chỉ dẫn quay. "
    "Không nhắc lại cùng một cử chỉ để kéo dài. Nếu đã đủ, để trống. Khi reaction_slots bằng 0, "
    "ghi chuỗi rỗng. Trong details chọn một khóa performance_cues dự phòng mỗi nhịp."
)
ENTRANCE = re.compile(r"\b(?:xuất hiện|tiến (?:vào|đến|lại)|đi tới|đến (?:gần|cạnh)|bước (?:vào|ra|từ|tới|đến))\b")
REACTION = re.compile(
    r"^(?:(?:khẽ|chậm rãi|hơi|vẫn|lặng lẽ|bỗng|nhẹ nhàng|thoáng|lại|chợt|cũng) )*"
    r"(?:nhìn|liếc|dõi|đưa mắt|ngước|nghiêng|cúi|ngẩng|chớp|nheo|nhíu|mím|bặm|nuốt|cắn|thả lỏng vai|"
    r"thả lỏng (?:hai|đôi) vai|buông thõng (?:(?:hai|đôi) )?vai|đưa tay xoa|"
    r"thở|hít|nín thở|lắng nghe|nghe|chờ|xoa|day|siết|miết|co|duỗi|bấu|rụt|rướn|nhích|mỉm cười)\b"
)
# New sentences can support an action, never carry out a transfer, decision or cut.
EVENT = re.compile(
    r'\b(?:nhờ|bảo|đáp|hỏi|nói|thì thầm|trả lời|đồng ý|gật|lắc đầu|định|quyết|nghĩ|nhớ|'
    r'kết|cắt|cảnh|nhịp cuối|máy quay|giây|phút|dừng|ngừng|rời|chạm|bước|đi|'
    r'buông(?! thõng (?:(?:hai|đôi) )?vai\.$)|'
    r'thả(?! lỏng (?:(?:hai|đôi) )?vai\.$)|đưa(?! mắt| tay xoa (?:trán|cổ tay|gáy|má)\.$)|'
    r'đẩy|(?<!khóa )kéo|luồn|nhấc|hạ|đặt|dịch|chuyển|trao|bật|tắt|ấn|bấm|'
    r'ra hiệu|chào|kể|chạy|rút|xin|bỏ về|viết|đóng|mở|bắt đầu|đầu tiên|cầm|lấy|làm|gỡ|chà|khâu|xỏ|ăn|đọc|phát|ghi|vang lên)\b|[“”"‘’:\d?!()]'
)
NEW_ITEM = re.compile(r"\b(?:chiếc|tấm|tờ|mẩu|cuốn|quyển|cái|tiếng|nhìn vào|dõi theo|nhìn xuống) (\w+)")
ANATOMY = set("mắt miệng môi trán tóc vai khuỷu cánh bàn ngón tay mặt cổ đầu chân gáy má lưng ngực vết".split())
PERSON = re.compile(r"\b(?:họ|ông|bà|cha|bố|ba|mẹ|má|con|anh|chị|em|cô|chú|khách|người (?!về|ra|sang|vào))\b")


def timed_beats(actions, cast, seconds, opening, final, entry, present=()):
    # Spend more time on preparation than on the cut. Cumulative rounding preserves odd seconds.
    total = 2 * len(actions) - 1
    known, elapsed = " ".join([entry, *present]), 0
    beats = []
    for i, action in enumerate(actions):
        last = i == len(actions) - 1
        end = round(seconds * min(total, 2 * (i + 1)) / total)
        here = [name for name in cast if contains(known, normalized(name))
                or (not ENTRANCE.search(normalized(action)) and contains(action, normalized(name)))]
        phase = "end" if final and last else "opening" if opening and not i else "development"
        duration = end - elapsed
        # Most of the final beat belongs to the locked action or line itself.
        slots = max(0, min(1 if last else 4, (duration - 2) // 4)) if here else 0
        beats.append(dict(action=action, phase=phase, seconds=duration, before_cast=here, reaction_slots=slots))
        known += " " + action
        elapsed = end
    return beats


def _safe_reaction(sentence, here, known, addresses):
    plain = normalized(sentence)
    if re.search(r"\b(?:đã|xong|hoàn thành|kết quả|thành công|dự định|đoán|tự nhủ|biết rằng|sắp)\b", plain):
        return False
    if not plain.endswith(".") or len(plain) > 160 or EVENT.search(plain):
        return False
    actor = next((name for name in here if plain.startswith(normalized(name) + " ")), None)
    if not actor or not REACTION.match(plain[len(normalized(actor)) + 1:]):
        return False
    if any(not REACTION.match(part) for part in re.split(r"\s+(?:rồi|sau đó|và)\s+", plain)[1:]):
        return False
    # Proper names and concrete items must already be present here.
    rest = sentence
    address = addresses.get(actor)
    if len(here) == 2 and address in {"mẹ", "ba", "bố", "cha", "con"}:
        # Only a terminal reference to the sole other person is unambiguous.
        rest = re.sub(r"\b(nhìn|sang|với|tay(?: của)?) " + address + r"(?=\.$)", r"\1", rest, flags=re.I)
    for name in sorted(here, key=len, reverse=True):
        rest = re.sub(rf"\b{re.escape(name)}\b", "", rest, flags=re.I)
    if any(c.isupper() for c in rest) or PERSON.search(normalized(rest)):
        return False
    return all(item in ANATOMY or contains(known, item) for item in NEW_ITEM.findall(plain))


def performance_details(data, supplied, reserved):
    beats = data["approved_beats"]
    if len(supplied) != len(beats):
        return [""] * len(beats)
    seen = {normalized(b["action"]).rstrip(".") for b in beats}
    known = data["entry_state"]
    seen.update(normalized(s).rstrip(".") for s in sentences(known))
    details = []
    for beat, text in zip(beats, supplied, strict=True):
        known += " " + beat["action"]
        kept = []
        for line in sentences(text):
            if len(kept) >= beat["reaction_slots"]:
                break
            key = normalized(line).rstrip(".")
            if key in seen or any(contains(line, normalized(quote).strip(".!?")) for quote in reserved):
                continue
            if _safe_reaction(line, beat["before_cast"], known, data.get("speaker_addresses", {})):
                kept.append(line)
                seen.add(key)
        detail = " ".join(kept)
        details.append(detail + " " if detail and len(detail) + len(beat["action"]) < 10000 else "")
    return details
