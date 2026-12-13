"""Give a timed, locked scene room to develop without changing its approved actions."""
import re

from app.application.review_opposition import contains, normalized
from app.application.screenplay_composition import sentences


DIRECTION = (
    "Viết lead_ins đúng một chuỗi mỗi nhịp approved_beats theo thứ tự. Ứng dụng đặt chuỗi này TRƯỚC action, "
    "giữ nguyên action và cắt ngay ở mốc cuối. seconds là thời lượng cả nhịp, kể cả action. "
    "Mở bằng chi tiết cho thấy trở ngại. Từ entry_state, cho thấy cách một người đổi thái độ qua phản ứng "
    "với bàn tay, vật hay âm thanh vừa thấy. Để chi tiết ấy chuẩn bị cho hình ảnh hoặc câu kết. "
    "Mỗi 4–5 giây diễn được một cử chỉ cụ thể. Viết 1–4 câu ngắn, mỗi câu bắt đầu đúng một tên trong "
    "before_cast, theo sau là ánh nhìn, lắng nghe, nét mặt, nhịp thở hoặc cử động nhỏ của bàn tay. "
    "Dùng động từ trực tiếp như nhìn, nghe, xoa, siết, chờ. Ưu tiên tương tác cụ thể qua lại. Không lặp hoặc làm trước action, "
    "thêm đạo cụ, lời nói, quyết định, chỉ đạo quay hay ghi số giây. Để chuỗi rỗng nếu chưa có ai "
    "hoặc hành động tự nó đã đủ. Trong details chọn một khóa performance_cues dự phòng cho mỗi nhịp."
)
ENTRANCE = re.compile(r"\b(?:xuất hiện|tiến (?:vào|đến|lại)|đi tới|đến (?:gần|cạnh)|bước (?:vào|ra|từ|tới|đến))\b")
REACTION = re.compile(
    r"^(?:(?:khẽ|chậm rãi|hơi|vẫn|lặng lẽ|bỗng|nhẹ nhàng|thoáng|lại|chợt|cũng) )*"
    r"(?:nhìn|liếc|dõi|đưa mắt|ngước|nghiêng|cúi|ngẩng|chớp|nheo|nhíu|mím|bặm|nuốt|cắn|"
    r"thở|hít|nín thở|lắng nghe|nghe|chờ|xoa|day|siết|miết|co|duỗi|bấu|rụt|rướn|nhích|mỉm cười)\b"
)
# New sentences can support an action, never carry out a transfer, decision or cut.
EVENT = re.compile(
    r'\b(?:nhờ|bảo|đáp|hỏi|nói|thì thầm|trả lời|đồng ý|gật|lắc đầu|định|quyết|nghĩ|nhớ|'
    r'kết|cắt|cảnh|nhịp cuối|máy quay|giây|phút|dừng|ngừng|buông|rời|thả|chạm|bước|đi|'
    r'đẩy|(?<!khóa )kéo|luồn|nhấc|hạ|đặt|dịch|đưa(?! mắt)|chuyển|trao|bật|tắt|ấn|bấm|'
    r'ra hiệu|chào|kể|chạy|rút|xin|bỏ về|viết|đóng|mở|bắt đầu|đầu tiên|cầm|lấy|làm|gỡ|chà|khâu|xỏ|ăn|đọc|phát|ghi|vang lên)\b|[“”"‘’:\d?!()]'
)
NEW_ITEM = re.compile(r"\b(?:chiếc|tấm|tờ|mẩu|cuốn|quyển|cái|tiếng|nhìn vào|dõi theo|nhìn xuống) (\w+)")
ANATOMY = set("mắt miệng môi trán tóc vai khuỷu cánh bàn ngón tay mặt cổ đầu chân gáy má lưng ngực vết".split())
PERSON = re.compile(r"\b(?:họ|ông|bà|cha|bố|ba|mẹ|má|con|anh|chị|em|cô|chú|khách|người (?!về|ra|sang|vào))\b")


def timed_beats(actions, cast, seconds, opening, final, entry):
    # Spend more time on preparation than on the cut. Cumulative rounding preserves odd seconds.
    total = 2 * len(actions) - 1
    known, elapsed = entry, 0
    beats = []
    for i, action in enumerate(actions):
        last = i == len(actions) - 1
        end = round(seconds * min(total, 2 * (i + 1)) / total)
        here = [name for name in cast if contains(known, normalized(name))
                or (not ENTRANCE.search(normalized(action)) and contains(action, normalized(name)))]
        phase = "end" if final and last else "opening" if opening and not i else "development"
        beats.append(dict(action=action, phase=phase, seconds=end - elapsed, before_cast=here))
        known += " " + action
        elapsed = end
    return beats


def _safe_reaction(sentence, here, known):
    plain = normalized(sentence)
    if not plain.endswith(".") or len(plain) > 160 or EVENT.search(plain):
        return False
    actor = next((name for name in here if plain.startswith(normalized(name) + " ")), None)
    if not actor or not REACTION.match(plain[len(normalized(actor)) + 1:]):
        return False
    if any(not REACTION.match(part) for part in re.split(r"\s+(?:rồi|sau đó|và)\s+", plain)[1:]):
        return False
    # Proper names and concrete items must already be present here.
    rest = sentence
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
        for line in sentences(text)[:min(4, beat["seconds"] // 3)]:
            key = normalized(line).rstrip(".")
            if key in seen or any(contains(line, normalized(quote).strip(".!?")) for quote in reserved):
                continue
            if _safe_reaction(line, beat["before_cast"], known):
                kept.append(line)
                seen.add(key)
        detail = " ".join(kept)
        details.append(detail + " " if detail and len(detail) + len(beat["action"]) < 10000 else "")
    return details
