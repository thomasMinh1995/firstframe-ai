"""Verify the physical slots of an unedited, explicitly ordered Vietnamese scene."""
import re
from dataclasses import dataclass

from app.application.scene_block_plan import _END, _TURN, turn_text
from app.application.scene_dialogue_check import DialogueCheck
from app.application.stream_blocks import Emit

# A cut may describe several simultaneous facts. Directing notes ("không thêm
# lời", "chưa cho thấy ...") constrain the writer, not the screenplay's prose.
_DIRECTIVE = re.compile(
    r"\b(?:hãy|đừng|cấm|yêu cầu|phải viết|không được|cho thấy|miêu tả|mô tả|"
    r"lời thoại|thêm lời|thêm thoại|chuyển cảnh|máy quay|dừng cảnh|kết cảnh|cắt cảnh|"
    r"giữ nhịp|phong cách|điểm nhìn|góc máy|chỉ dẫn|bỏ qua|viết lại|trả về|hướng dẫn|tác giả)\b", re.IGNORECASE
)
_INTERRUPTION = re.compile(r"\b(?:rồi|sau đó|dứt|ngừng|xong|dừng|bỏ tay|thôi)\b", re.IGNORECASE)
_NEUTRAL = re.compile(r"(?:hãy )?viết (?:một )?cảnh(?: này)?(?: ngắn)?(?: bằng tiếng việt)?", re.IGNORECASE)


def _norm(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.casefold()))


# Equivalence is local to the action being checked. Keep direction, quantity,
# negation and aspect markers. Never use similarity of the whole scene.
_ADVERB = re.compile(r"\b(?:nhẹ nhàng|khẽ|chậm rãi|từ từ) ")


def _wording(text: str) -> str:
    text = _norm(text)
    text = _ADVERB.sub("", text)
    text = re.sub(r"\b(?:chiếc|cái) (?=\w)", "", text)
    text = re.sub(r"\b(?:lá|bức) thư\b", "thư", text)
    text = re.sub(r"\b(?:quyển|cuốn) sách\b", "sách", text)
    text = re.sub(r"\bgõ (?:bàn )?phím máy tính\b", "đánh máy", text)
    text = re.sub(r"\b(?:vẫn đang|vẫn|đang|tiếp tục)\b", "đang", text)
    return re.sub(r"\bđứng yên (?=trên |ở |sát |bên |dưới )", "dừng ", text)


def _implied(steps: tuple[str, ...], state: str) -> bool:
    """Only drop an outcome entailed by this particular final motion."""
    last = _wording(steps[-1])
    state = _wording(state)
    if " " + state + " " in " " + last + " ":
        return True
    if m := re.fullmatch(r"(.+?) (khép|đóng|mở) hẳn", state):
        return last.endswith(f"{m[2]} hẳn {m[1]}")
    if m := re.fullmatch(r"(.+?) tắt", state):
        return bool(re.search(rf"\btắt {re.escape(m[1])}(?: bằng tay (?:trái|phải))?$", last))
    if m := re.fullmatch(r"(.+?) (?:vừa )?chạm (.+)", state):
        # A more precise ordinal still entails contact with that surface.
        # Arbitrary noun prefixes do not ("bàn phím" is not a "bàn").
        place = re.sub(r" (?:đầu tiên|thứ (?:hai|ba|tư|năm|sáu|bảy|tám|chín|\d+))$", "", last)
        place = re.sub(r"\b(lên|xuống) (?:phiến|tấm) (?=đá$|gỗ$|kính$|ván$)", r"\1 ", place)
        return any(t.endswith((f"đặt {m[1]} xuống {m[2]}", f"đặt {m[1]} lên {m[2]}")) for t in (last, place))
    if m := re.fullmatch(r"(.+?) nằm (trên|dưới) (.+)", state):
        direction = "(?:lên|xuống|trên)" if m[2] == "trên" else "dưới"
        place = rf"{direction} {re.escape(m[3])}"
        take, _, hang = last.partition(" rồi ")
        if (m[2] == "trên" and hang == "vắt lên " + m[3]
                and re.search(rf"\b(?:rút|gỡ|nhấc) (?:tấm )?{re.escape(m[1])} khỏi \w+(?: \w+)?$", take)):
            return True
        if re.search(rf"\bđặt {re.escape(m[1])} {place}$", last):
            return True
        # A subjectless continuation inherits the immediately preceding prop.
        return (len(steps) > 1 and bool(re.fullmatch(rf"đặt {place}", last))
                and (" " + _wording(steps[-2])).endswith(" " + m[1]))
    if m := re.fullmatch(r"(.+?) (?:vừa )?rời (.+)", state):
        return last.endswith((f"rút {m[1]} khỏi {m[2]}", f"rút {m[1]} ra khỏi {m[2]}",
                              f"nhấc {m[1]} khỏi {m[2]}"))
    if m := re.fullmatch(r"(.+?) (?:vừa )?gấp đôi", state):
        return last.endswith(f"gấp đôi {m[1]}")
    if m := re.fullmatch(r"(.+?) (?:vừa )?gãy đôi", state):
        return bool(re.search(rf"\bbẻ đôi (?:viên |thanh )?{re.escape(m[1])}$", last))
    if m := re.fullmatch(r"(.+?) (?:vừa )?úp xuống", state):
        return last.endswith(f"úp {m[1]} xuống")
    return False


def _release_target(steps: tuple[str, ...], state: str) -> str:
    """Attach the release point only to the same actor's final gesture."""
    match = re.fullmatch(r"(?:bàn )?tay (\w+(?: \w+){0,2}) rời (.+)", state)
    if not match or not all(word[0].isupper() for word in match[1].split()):
        return ""
    actor = match[1] + " "
    if steps[-1] == actor + "thả tay":
        return match[2]
    if (len(steps) >= 2 and steps[-1] == "thả tay" and steps[-2].startswith(actor)
            and steps[-2][len(actor):][:1].islower()):
        return match[2]
    return ""


def _terminal_state(limits: str, stop: str) -> str:
    match = _END.search(limits)
    if not match or match[2].strip() != stop:
        return ""
    tail = re.split(r"[.!?;]", limits[match.end():], maxsplit=1)[0]
    facts = [stop]
    for part in tail.split(","):
        part = part.strip()
        if not part or part.casefold().startswith(("không ", "chưa ", "đừng ")) or _DIRECTIVE.search(part):
            continue
        # Do not turn an arbitrary style instruction into an action.
        if not re.search(r"\b(?:vẫn|còn|đang|chưa|không|mở|đóng|khép|nằm|giữ|đứng yên)\b", part, re.IGNORECASE):
            return ""
        facts.append(part)
    return ", ".join(facts)


def _attachment(steps: tuple[str, ...], target: str, qualifier: str) -> str:
    """Use a back-reference only when object, attachment and anchor all agree."""
    if len(steps) != 2 or steps[1] != "thả tay":
        return ""
    match = re.fullmatch(rf"{re.escape(target)} vẫn (buộc|móc|gắn|cài) (vào [\w ]+)", qualifier)
    if not match or not steps[0].endswith(f" {match[1]} {target} {match[2]}"):
        return ""
    return f"{target[0].upper()}{target[1:]} vẫn {match[1]} ở đó."


@dataclass(frozen=True)
class ActionCheck:
    steps: tuple[str, ...]
    ending: str
    cast: tuple[str, ...] = ()
    bounded: bool = False

    def _restored(self) -> str:
        text = self.steps[0]
        for step in self.steps[1:]:
            text += (". " if step[0].isupper() else " rồi ") + step
        if self.ending:
            primary, _, qualifier = self.ending.partition(", ")
            lift = re.fullmatch(r"(.+?) rời (.+)", primary)
            target = _release_target(self.steps, primary)
            if target and (attachment := _attachment(self.steps, target, qualifier)):
                return text + ". " + attachment
            if lift and text.endswith((f"nhấc {lift[1]}", f"nhấc {lift[1]} ra")):
                target = lift[2]
            if target:
                text += " khỏi " + target
            if target or _implied(self.steps, primary):
                if qualifier:
                    text += ", " + qualifier
            else:
                text += ". " + self.ending[0].upper() + self.ending[1:]
        return text + "."

    def check(self, text: str) -> str:
        # Consume each occurrence once, within this slot only. In particular,
        # mentioning a later action in dialogue cannot satisfy an earlier one.
        actual = _norm(text)
        for step in self.steps:
            if _ADVERB.search(_norm(step)) and _norm(step) not in actual:
                return self._restored()
        if _TURN.search(_norm(turn_text(text, self.cast))) or any(c in text for c in ('"', "“", "”", "‘", "’", "'")):
            return self._restored()
        if not self.ending and not self.bounded:
            # Ongoing slots contain one action. Preserve the writer's staging
            # and allow equivalent aspect markers when the gesture is present.
            actual = _wording(text)
            motion = _wording(self.steps[0])
            if not (actual + " ").startswith(motion + " "):
                # A sustained gesture adjacent to the line need not say "đang".
                actor, _, gesture = motion.partition(" đang ")
                motion = f"{actor} {gesture}"
                if (not re.match(r"(?:xoay|quay|khuấy|vuốt|lắc|gõ|quấn|siết|lau)\b", gesture)
                        or not (actual + " ").startswith(motion + " ")):
                    return self._restored()
            if _INTERRUPTION.search(actual[len(motion):]):
                return self._restored()
            return text

        # Leave no unverified actor or extra event between the ordered steps
        # and the cut. The last step may itself already express the state.
        remaining = " " + _wording(text) + " "
        for index, step in enumerate(self.steps):
            before, found, rest = remaining.partition(" " + _wording(step) + " ")
            links = ("", "dứt lời", "nghe xong", "nói xong") if not index else ("", "rồi", "và", "sau đó")
            if not found or before.strip() not in links:
                return self._restored()
            remaining = " " + rest
        if not self.ending:
            return self._restored() if remaining.strip() else text
        primary, _, qualifier = self.ending.partition(", ")
        if target := _release_target(self.steps, primary):
            if _attachment(self.steps, target, qualifier):
                return self._restored()
            if remaining.strip() == _wording("khỏi " + target + " " + qualifier):
                return text
        elif _implied(self.steps, primary):
            if remaining.strip() == _wording(qualifier):
                return text
            if not remaining.strip() and qualifier and len(text) + len(qualifier) + 3 <= 10000:
                return text.rstrip(" .") + ", " + qualifier + "."
        elif remaining.strip() == _wording(self.ending):
            return text
        return self._restored()


def action_checks(tasks: list[dict], keep: str, instruction: str,
                  cast: tuple[str, ...] = ()) -> dict[int, ActionCheck]:
    """Compile only unambiguous source facts. New author edits outrank the outline."""
    keep = " ".join(keep.split())
    extra = " ".join(instruction.split())
    if keep:
        extra = extra.removesuffix(keep).strip(" .")
    if extra and not _NEUTRAL.fullmatch(extra):
        return {}
    checks = {}
    for task in tasks:
        steps = tuple(task["actions"])
        if not steps:
            continue
        # "Sau khi ..." can name the same completed gesture, with the
        # classifier omitted. Keep distinct conditions and other objects.
        if task.get("bounded") and len(cast) == 1 and len(steps) == 2:
            motion = _wording(steps[0].removeprefix(cast[0] + " "))
            cue = _wording(steps[1])
            if (_PHYSICAL.match(cue) and " " in cue
                    and re.fullmatch(rf"{re.escape(cue)}(?: (?:đỏ|xanh|vàng|đen|trắng|tím|nâu))?", motion)):
                steps = steps[:1]
        ending = ""
        if "stop" in task:
            ending = _terminal_state(keep, task["stop"])
            if not ending:
                continue
        parts = (*steps, ending) if ending else steps
        if any(not re.fullmatch(r"[\w ,–-]+", p) or not _norm(p) or _DIRECTIVE.search(p)
               or _TURN.search(turn_text(p, cast)) for p in parts):
            continue
        if sum(map(len, parts)) + 5 * len(parts) <= 10000:
            checks[task["block"] - 1] = ActionCheck(steps, ending, cast, bounded=bool(task.get("bounded")))
    return checks


_QUIET = re.compile(r"(?:không (?:có )?(?:lời )?thoại|im lặng(?: hoàn toàn)?|hoàn toàn im lặng)\.\s+", re.IGNORECASE)
_PHYSICAL = re.compile(
    r"(?:đặt|lật|tháo|gỡ|đưa|hạ|nâng|rút|nhấc|gập|gấp|xoay|khép|đóng|mở|bật|tắt|kéo|"
    r"đẩy|buông|thả|ấn|luồn|khóa|hứng|bóc|dán|vắt|bẻ|cầm|buộc|nhắm|đứng|bước|quay)\b"
)


def silent_actions(action: str, keep: str, actor: str) -> list[dict]:
    """Two visible beats by one named actor with an explicit, positive cut."""
    keep = " ".join(keep.split())
    quiet = _QUIET.match(keep)
    cut = _END.match(keep, quiet.end()) if quiet else None
    if (not cut or cut[1].lower() not in {"khi", "lúc", "ở"} or len(_END.findall(keep)) != 1
            or _DIRECTIVE.search(keep) or not re.fullmatch(r"[^\W\d_]+(?: [^\W\d_]+){0,2}", actor)):
        return []
    stop = cut[2].strip()
    tail = keep[cut.end():].rstrip(".")
    if (re.search(r"\b(?:chưa|không|trước khi)\b", stop, re.IGNORECASE)
            or re.search(r"\b(?:sau đó|rồi|tiếp theo)\b", tail, re.IGNORECASE)
            or not re.fullmatch(r"(?:, [\w ]+)*(?:\. (?:chưa|không) [\w ]+)?", tail, re.IGNORECASE)):
        return []
    source = " ".join(action.split()).removesuffix(".")
    if (not source.startswith(actor + " ") or len(source) > 500
            or re.search(r"\b(?:hoặc|nếu|có thể|đừng|tùy|không được|giả sử|hay là)\b", source + " " + keep,
                         re.IGNORECASE)):
        return []
    body = source[len(actor) + 1:]
    wait = re.fullmatch(rf"([\w ]+)\. Sau khi ([\w ]+), {re.escape(actor)} mới ([\w ]+)", body)
    if wait:
        first, cue, last = wait.groups()
    elif body.count(" rồi ") == 1 and re.fullmatch(r"[\w ]+", body):
        first, last = body.split(" rồi ")
        cue = ""
    else:
        return []
    if (not _PHYSICAL.match(first) or not _PHYSICAL.match(last)
            or any(w[0].isupper() for w in (first + " " + cue + " " + last).split())):
        return []
    steps = [actor + " " + first]
    if cue and cue not in first:
        steps.append(cue[0].upper() + cue[1:])
    # A nominal framing instruction is not a sentence to append to the script.
    face = re.fullmatch(r"(mặt [\w ]+) của ([\w ]+)", stop)
    if face and (" " + face[2] + " ") in (" " + first + " ") and last.startswith("lật " + face[1] + " "):
        if _terminal_state(keep, stop) != stop:
            return []
        stop = ""
    elif not re.search(r"\b(?:rời|nằm|đứng|chạm|mở|tắt|sáng|khép|đóng|buông|hiện|dừng|giữ|đứng yên)\b", stop):
        return []
    if (m := re.fullmatch(r"(.+?) (khép|đóng|mở) hẳn", stop)) and last == f"{m[2]} {m[1]}":
        last = f"{m[2]} hẳn {m[1]}"
    final = {"block": 2, "actions": [actor + " " + last], "bounded": True}
    if stop:
        final["stop"] = stop
    return [{"block": 1, "actions": steps, "bounded": True}, final]


def checked_text(check: ActionCheck | DialogueCheck, kind: str, speaker: str, text: str) -> str:
    if isinstance(check, DialogueCheck):
        return check.check(text) if kind == "dialogue" and speaker == check.speaker else text
    return check.check(text) if kind == "action" else text


def checked_emitter(emit: Emit, checks: dict[int, ActionCheck | DialogueCheck]) -> Emit:
    """Present the same checked text without mutating the stream reader's raw items."""
    def forward(event):
        if event and (check := checks.get(event["index"])):
            block = event["block"]
            event = {**event, "block": {**block, "text": checked_text(check, **block)}}
        emit(event)

    return forward
