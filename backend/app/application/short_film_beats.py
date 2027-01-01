"""Expand a timed Vietnamese scene around its saved actions and authored cut."""
import json
import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

from pydantic import ConfigDict, Field, create_model

from app.api.schemas.provenance import TextProvenance
from app.api.schemas.screenplays import SceneWritingResult, WrittenDialogue
from app.application.ai_provider import StructuredRequest
from app.application.closing_gesture import chair_cue, names_another_speaker
from app.application.generated_language import bilingual_ai_enabled
from app.application.scene_timing import seconds_for
from app.application.film_duration import film_duration
from app.application.review_opposition import FINAL_QUOTE, contains, normalized
from app.application.scene_count import NUMBER
from app.application.scene_development import (
    DIRECTION, PERFORMANCE, allows_extra_motion, gesture_key, opening_context, performance_details,
    performed_seconds, scene_pacing, timed_beats,
)
from app.application.scene_dialogue import (
    DIVIDED_LIFT, FAMILY, LIFT_COUNT, TIMED_LIFT, WORK, evidence_slot, agreement_before_moving, agreement_words,
    applies, in_sequence, observation_slot, pending_result, proposed_lift, quiet_scene,
    recording_windows, requires_agreement, spoken_offer, wrong_voice,
)
from app.application.screenplay_composition import (
    DialogueTurn, SceneSourceConflict, cast_names, dialogue_key, dialogue_problem,
    sentences, speaker_addresses, speaker_voices, spoken_text,
)

SHORT = re.compile(r"\b(?:2|hai)\s*(?:[-–—]|đến|tới)\s*(?:3|ba)\s*phút\b", re.I)
NUMBERED_STOP = re.compile(rf"\bcảnh ({NUMBER})(?: chỉ có [^.!?;\n]{{1,80}}? và)? (?:dừng|kết(?: thúc)?) (?:khi|lúc|ở) ([^.!?;\n]+)", re.I)
FINAL_ACTION_STOP = re.compile(r"^\s*(?:dừng|cắt)(?: ngay)? (?:khi|lúc|ở|tại) ([^.!?;\n]+)", re.I)
APPROVED_CUT = re.compile(r"\b(?:cắt|dừng|kết thúc) (?:đúng |ngay )?(?:ở |tại )?(?:nhịp|mốc|hành động) cuối (?:của )?cảnh\b", re.I)
HAND_STOPS = (re.compile(r"\b(?:(?:dừng|ngừng) (?:tay|lại)|khựng tay lại)\b", re.I),
              re.compile(r"\b(?:(?:thả|buông|rời) (?:nhẹ )?tay|bàn tay (?:của )?(?:\w+ ){1,3}(?:thả|buông|rời))\b", re.I))

SLIDER_SUBJECT = re.compile(
    r"(?:^|[,;] *|\b(?:và|rồi) )(?:(?:chiếc|cái) )?"
    r"(?:con trượt|thanh trượt|đầu khóa|khóa kéo)(?: (?:của )?khóa(?: kéo)?)?"
    r"(?: (?:bỗng|chợt|đột ngột|bất chợt))?$"
)


def hand_events(actions, stop):
    """Match a spoken-language release only for the locked actor and held object."""
    release = re.fullmatch(r"(.+?) (?:buông|thả) tay khỏi ((?:chiếc|cái) \w+)", normalized(stop).rstrip("."))
    if not release:
        return actions
    actor, item = map(re.escape, release.groups())
    if detail := re.search(rf"\b{item} (áo|quần)\b", normalized(" ".join(actions[:-1]))):
        item += rf"(?: {detail[1]})?"
    relax = r"(?:thả lỏng (?:các )?ngón tay (?:và|rồi) )?"
    cue = re.compile(rf"{actor} (?:{relax}buông hẳn {item} ra|buông ngón tay ra khỏi {item})[.!]?")
    return [stop if cue.fullmatch(normalized(line)) else line for line in actions]


def hand_stop_match(cue, action):
    # Keep offsets in the supplied string. A jam and a hand stop can share a sentence.
    for match in cue.finditer(action):
        pause = normalized(match[0]) in {"dừng lại", "ngừng lại"}
        if not pause or not SLIDER_SUBJECT.search(normalized(action[:match.start()])):
            return match


def performed_hand_stop(cue, action):
    # Use a single representation for both the match offsets and the negation prefix.
    action = normalized(action)
    match = hand_stop_match(cue, action)
    if not match:
        return False
    prefix = action[:match.start()]
    if match[0].lower().startswith("bàn tay "):
        prefix = action[:match.end()].rsplit(" ", 1)[0]
    return not re.search(r"\b(?:chưa|không|sắp|sẽ|định|muốn|chuẩn bị)(?: hề| vội)?\s*$", prefix, re.I)


CUT_NOTE = re.compile(r"^(?:cắt\b|câu thoại cuối\b|điểm dừng\b|[^.!?]{1,40}\bchưa trả lời\b)", re.I)
ONLY_DIALOGUE = re.compile(r"\b(?:không (?:thêm )?(?:có )?(?:lời )?thoại ngoài|chỉ (?:có )?(?:một|1) câu|chỉ (?:có )?(?:câu|lời thoại) cuối)\b")
SPOKEN_COORDINATION = re.compile(r"^[^.!?]{1,65} thống nhất bằng lời (?:cách|thời điểm|khi nào) [^.!?]+[.!?]$", re.I)
FAMILY_CALL = re.compile(r"\bgọi [^.!?;,]{1,50}? là [“\"']?(ba|bố|cha|mẹ)\b")
FAMILY_REPLY = re.compile(
    r"(?:được(?: chứ| rồi)?|ừ|vâng|dạ|nhất trí),? (?P<address>bố|ba|cha|mẹ|con)(?: ạ)?[.!?]", re.I)
PERMISSION = re.compile(r"^(?:khẽ )?(?:cất (?:lời|tiếng) )?(?:đề nghị|nhờ|xin(?: phép)?) (ba|bố|cha|mẹ) cho (?:phép )?(?:con )?(.+)\.$", re.I)
WORK_PHRASE = re.compile(r"\b(?:xỏ|luồn|khâu|gỡ|chà|ghì|giữ|đặt|bấm|mở|đóng|dời|kéo|nhấc|bật|tắt) \w+")
CONTRIBUTION = re.compile(r"^(giữ|ghì|đỡ|nhấc|kéo|đẩy|cầm)\s+(.+)$", re.I)
ACKNOWLEDGEMENT = re.compile(
    r"^(?:ừ|được|dạ|vâng)(?:, (?:con|ba|bố|cha|mẹ|giữ (?:vậy|thế)(?: nhé)?|(?:cao|thấp) (?:lên|xuống) chút))?[.!]?$"
)
CUES = {
    "look": "hạ mắt về chỗ hai tay đang làm việc.",
    "weight": "dồn người về phía trước, giữ thân người cho vững.",
    "shoulders": "hạ hai vai, mắt vẫn hướng về việc trước mặt.",
    "steady": "giữ khuỷu tay sát người để thao tác được chắc hơn.",
    "effort": "lấy một hơi ngắn, dồn lực từ cẳng tay.",
    "angle": "nghiêng mặt để nhìn rõ điểm đang thao tác.",
    "breath": "thở ra chậm, giữ nguyên tư thế thêm một nhịp.",
    "wrist": "nhích cổ tay một chút để đặt lực cho vừa.",
    "rest": "giữ im lặng trong một nhịp, vai hạ thấp.",
    "ease": "để nhịp cử động chậm lại.",
    "notice": "đưa mắt theo phần việc đang làm dở.",
    "focus": "thu tầm mắt về điểm cần thao tác.",
    "near": "cúi thấp hơn một chút để nhìn rõ.",
    "approach": "hướng người về chỗ đang làm dở.",
    "quiet": "giữ nhịp thở nhẹ trong lúc chuẩn bị.",
}


@dataclass(frozen=True)
class ShortFilmBeats:
    request: StructuredRequest
    actions: list[str]
    heading: str
    closing: WrittenDialogue | None
    cast: list[str]
    used_cues: set[str]
    seconds: int
    spoken_beats: set[int]
    reserved_lines: set[str]
    authored_speech: dict[int, WrittenDialogue]
    reported: dict[int, tuple[str, WrittenDialogue]]
    previous_actions: tuple[str, ...] = ()
    prior_gestures: frozenset[str] = frozenset()

    def _dialogue(self, source, turns, decisions):
        dialogue = {}
        actions = {normalized(action) for action in self.actions}
        seen = {dialogue_key("", line) for line in self.reserved_lines}
        seen.update(dialogue_key(line.speaker, line.text) for _, line in self.reported.values())
        seen.update(dialogue_key(line.speaker, line.text) for line in self.authored_speech.values())
        said = set(_spoken_reports(self.actions, self.cast))
        pending, accepted = [], {}
        for index, line in enumerate(turns):
            text = spoken_text(line.speaker, line.text).strip()
            text = spoken_offer(text, line.speaker, source, line.after_action)
            key = dialogue_key(line.speaker, text)
            turn = {"speaker": line.speaker, "text": text}
            decision = {"from": line.after_action, "to": None, "reason": "timing"}
            decisions.append(decision)
            if _utterance(key) in said or key in seen:
                decision["reason"] = "duplicate"
                continue
            if not key or dialogue_problem(turn, source, actions, optional=True):
                decision["reason"] = "invalid_turn"
                continue
            if wrong_voice(text, source["speaker_self_references"].get(line.speaker),
                           source["speaker_addresses"].get(line.speaker)):
                decision["reason"] = "voice"
                continue
            if pending_result(turn, line.after_action, source):
                decision["reason"] = "unverified_result"
                continue
            slot = observation_slot(turn, line.after_action, source, turns)
            if slot is None or (dialogue and slot < max(dialogue)):
                continue
            if not in_sequence(turn, slot, dialogue.get(slot, []), source, self.reserved_lines,
                               prior=dialogue.get(slot - 1, ()), previous_actions=self.previous_actions,
                               coordinating=slot in self.spoken_beats):
                if slot == line.after_action:
                    pending.append((index, slot, turn, key, decision))
                continue
            seen.add(key)
            accepted[index] = slot
            dialogue.setdefault(slot, []).append({"kind": "dialogue", **turn})
            decision.update(to=slot, reason="kept" if slot == line.after_action else "after_observation")

        # Reserve every valid exchange first. Only a rejected, independent line
        # can move to a free gap. Never split an exchange or cross a silent beat.
        for index, slot, turn, key, decision in pending:
            if key in seen:
                decision["reason"] = "duplicate"
                continue
            if (self.reported or self.authored_speech or self.spoken_beats
                    or source["required_coordination_after_action"] or slot in dialogue
                    or any((t.speaker, dialogue_key(t.speaker, t.text)) != (turn["speaker"], key)
                           for t in turns if t.after_action == slot)):
                continue
            target = evidence_slot(turn, slot, source)
            if target is None:
                continue
            decision["reason"] = "no_safe_gap"
            span = range(min(slot, target), max(slot, target) + 1)
            if any(i not in source["dialogue_after_action"] or str(i) in source["cooperation"]
                   or i in dialogue for i in span):
                continue
            if any((other < index and placed >= target) or (other > index and placed <= target)
                   for other, placed in accepted.items()):
                continue
            if not in_sequence(turn, target, [], source, self.reserved_lines,
                               previous_actions=self.previous_actions):
                continue
            seen.add(key)
            accepted[index] = target
            dialogue[target] = [{"kind": "dialogue", **turn}]
            decision.update(to=target, reason="before_action" if target < slot else "after_result")
        for slot, lines in dialogue.items():
            if lead := source["cooperation"].get(str(slot)):
                dialogue[slot] = _cooperation_exchange(lines, lead)
                for index, placed in accepted.items():
                    if placed == slot:
                        line = turns[index]
                        if not any((t["speaker"], t["text"]) == (line.speaker, line.text) for t in dialogue[slot]):
                            decisions[index].update(to=None, reason="coordination")
        for beat in source.get("required_coordination_after_action", []):
            if {line["speaker"] for line in dialogue.get(beat, [])} != set(self.cast):
                raise ValueError("Both characters must speak in the approved coordination beat.")
        return dialogue

    def render(self, response, preserves_cut=None, performance=None, *, new_fields=None, decisions=None):
        source = json.loads(self.request.input_text)
        keyed = "details" not in self.request.response_model.model_fields
        beats = source["approved_beats"]
        # A previously parsed, positional response can still be rendered. Never shift a partial list.
        if keyed and "details" in response and isinstance(response.get("lead_ins"), list):
            old = response["lead_ins"]
            response = {k: v for k, v in response.items() if k in self.request.response_model.model_fields}
            response = {**response, "lead_ins": {
                b["lead_in"]: old[i] if len(old) == len(beats) else ""
                for i, b in enumerate(beats) if "lead_in" in b
            }}
        output = self.request.response_model.model_validate(response)
        if keyed:
            values = output.lead_ins.model_dump()
            leads = [values.get(b.get("lead_in"), "") for b in beats]
        else:
            leads = output.lead_ins
        dialogue = self._dialogue(source, getattr(output, "dialogue", ()),
                                  decisions if decisions is not None else [])
        if not allows_extra_motion(source):
            leads = [""] * len(beats)
        elif self.prior_gestures:
            addresses = source.get("speaker_addresses", {})
            leads = [" ".join(s for s in sentences(text) if gesture_key(s, self.cast, addresses) not in self.prior_gestures)
                     for text in leads]
        details = performance_details(source, leads, self.reserved_lines)
        if preserves_cut and any(details) and not preserves_cut(details):
            for i, detail in enumerate(details):
                if detail and not preserves_cut([detail if j == i else "" for j in range(len(details))]):
                    details[i] = ""
            if not preserves_cut(details):
                details = [""] * len(details)
        blocks, used = [], self.used_cues.copy()
        room = (200 - len(self.actions) - bool(self.closing) - sum(map(len, dialogue.values()))
                + len(self.spoken_beats) - sum(bool(prefix) for prefix, _ in self.reported.values()))
        for index, action in enumerate(self.actions):
            standalone = (index in self.authored_speech or
                          (index in self.reported and not self.reported[index][0]))
            if standalone and room > 0 and details[index].strip():
                blocks.append({"kind": "action", "text": details[index].strip()})
                room -= 1
                if new_fields is not None:
                    new_fields["action"].append(details[index].strip())
            blocks.extend(dialogue.get(index, []))
            if new_fields is not None:
                new_fields["dialogue"].extend(turn["text"] for turn in dialogue.get(index, []))
            if index in self.authored_speech:
                blocks.append(self.authored_speech[index].model_dump())
                continue
            if index in self.spoken_beats:
                continue
            actor = _leading_actor(action, self.cast)
            detail = details[index]
            if not leads and actor:
                options = [name for name in _cue_options(action) if name not in used]
                cue = output.details[index]
                selected = cue if cue in options else next(iter(options), None)
                if selected:
                    used.add(selected)
                    detail = f"{actor[0].upper() + actor[1:]} {CUES[selected]} "
            if index in self.reported:
                prefix, line = self.reported[index]
                if prefix:
                    blocks.append({"kind": "action", "text": detail + prefix})
                    if new_fields is not None:
                        new_fields["action"].append(detail)
                blocks.append(line.model_dump())
            else:
                blocks.append({"kind": "action", "text": detail + action})
                if new_fields is not None:
                    new_fields["action"].append(detail)
        if self.closing:
            blocks.append(self.closing.model_dump())
        scene = SceneWritingResult(scene={"heading": self.heading, "blocks": blocks}).scene
        if performance is not None:
            # Rehearsal estimate after all filters. No seconds for unused slots or implicit pauses.
            actions = [b.text for b in scene.blocks if b.kind == "action"]
            visible = performed_seconds(actions, self.cast)
            spoken = sum(len(b.text.split()) for b in scene.blocks if b.kind == "dialogue")
            performance.update(
                retained=sum(len(sentences(d)) for d in details if d and any(a.startswith(d.strip()) for a in actions)),
                estimated_seconds=round(visible + spoken * 60 / 190),
            )
        return scene


def _leading_actor(text, cast):
    return next((name for name in sorted(cast, key=len, reverse=True)
                 if re.match(r"^" + re.escape(normalized(name)) + r"(?!\w)", normalized(text))), None)


def _reported_permission(action, cast):
    """A named child addresses the one named parent in the present, before any reply."""
    report = re.fullmatch(
        r"(.+?) (?:(?:và|rồi) (?:khẽ )?nói (?:rằng )?(?:cô|anh|cậu) nhờ|nói xin) "
        r"(ba|bố|cha|mẹ) cho (?:phép )?(?:con )?([^,:;.!?]+)\.", action, re.I)
    if not report or not (speaker := _leading_actor(report[1], cast)):
        return None
    lead, parent, task = report.groups()
    parent = normalized(parent)
    listener = next((name for name in cast if name != speaker), "")
    title = "bà" if parent == "mẹ" else "ông"
    direct = normalized(lead) == normalized(speaker) and normalized(action).startswith(normalized(speaker) + " nói xin ")
    if not normalized(listener).startswith(title + " ") or not (direct or _faces(lead, speaker, listener)):
        return None
    if re.search(r"\b(?:đã|sẽ|chưa|không|muốn|định|và|rồi|xong|sau đó|hôm qua|đồng ý|gật đầu|"
                 r"nhưng|nếu|nhé|nha|ạ|từ chối)\b", task, re.I):
        return None
    # The same listener is now being addressed directly.
    task = re.sub(rf"\b(hồi|lúc|khi|thuở) {title}\b", rf"\1 {parent}", task, flags=re.I)
    return ("" if direct else lead + "."), WrittenDialogue(
        kind="dialogue", speaker=speaker, text=f"{parent.capitalize()} cho con {task} được không?")


def _faces(lead, speaker, listener):
    return re.fullmatch(
        rf"{re.escape(speaker)} (?:(?:ngẩng đầu |ngước (?:lên )?)?nhìn(?: lên| sang)?|quay sang(?: nhìn)?) {re.escape(listener)}", lead, re.I)


def direct_permission(action, cast):
    """Recognize a spoken request, keeping any visible lead with its named speaker."""
    if len(cast) != 2:
        return None
    match = re.fullmatch(
        r"(.+?) (?:(?:rồi|và) )?(?:khẽ )?(?:nói|hỏi)[:,]? "
        r"((mẹ|ba|bố|cha) cho (?:phép )?con [^,:;.!?]+ (?:nhé|nha|ạ|được không)[.!?])", action, re.I)
    if not match:
        return _reported_permission(action, cast)
    if not (speaker := _leading_actor(match[1], cast)):
        return None
    lead, words, address = match.groups()
    if normalized(lead) != normalized(speaker):
        listener = next((name for name in cast if name != speaker), None)
        if not listener or not (_faces(lead, speaker, listener) or _faces(lead, speaker, address)):
            return None
    prefix = "" if normalized(lead) == normalized(speaker) else lead + "."
    return prefix, WrittenDialogue(kind="dialogue", speaker=speaker, text=words[0].upper() + words[1:])


def _utterance(words):
    # Preserve negation and the whole object. Only a closing politeness particle may differ.
    return re.sub(r" (?:nhé|nha|ạ)$", "", words)


def _spoken_reports(actions, cast):
    # Some reports must remain in prose. They still reserve the words the actor has spoken.
    listener = "|".join(re.escape(normalized(name)) for name in cast)
    cue = rf"(?:nói|nhắc|hỏi|bảo|đáp(?: lại(?: lời (?:{listener}))?)?|trả lời)"
    for action in actions:
        line = normalized(action)
        m = re.fullmatch(rf"(.+?) {cue}(?: với (?:{listener}))? rằng (.+)", line)
        if (m and _leading_actor(m[1], cast)
                and not re.search(r"\b(?:chưa|không|định|muốn|sắp|sẽ|chuẩn bị|chờ|đợi|nhờ)\b", m[1])):
            yield _utterance(dialogue_key("", m[2]))


def _family_exchange(action, cast):
    """Recover a direct request or reply, not a third-person report introduced by 'rằng'."""
    if len(cast) != 2:
        return None
    action = " ".join(unicodedata.normalize("NFC", action).split())
    speech = re.fullmatch(
        r"(.+?) (?:(?:và|rồi) )?(?:khẽ )?(?:nói|hỏi|đáp(?: lại)?|trả lời) rằng (.+[.!?])", action, re.I)
    if not speech or not (speaker := _leading_actor(speech[1], cast)):
        return None
    lead, words = speech.groups()
    listener = next((person for person in cast if person != speaker), None)
    if not listener:
        return None
    prefix = ""
    if normalized(lead) != normalized(speaker):
        look = r"(?:(?:ngẩng đầu |ngước |ngẩng mặt )?nhìn(?: lên| sang)?|quay sang)"
        if not re.fullmatch(
                rf"{re.escape(speaker)} (?:{look} {re.escape(listener)}|(?:khẽ )?gật đầu)", lead, re.I):
            return None
        prefix = lead + "."
    # Restrict to a vocative followed by a present coordination request or confirmation.
    offer = (r"(?:mẹ|ba|bố|cha|con) (?:(?:giúp|phụ) (?:con|mẹ|ba|bố|cha) )?"
             r"(?:nhấc|nâng|bưng|giữ|đỡ) [^,:;.!?]+ (?:nhé|đi|nào)[.!?]")
    reply = (r"(?:được(?: chứ| rồi)?|ừ|vâng|dạ),? (?:con|mẹ|ba|bố|cha)"
             r"(?:,? để (?:mẹ|ba|bố|cha|con) (?:cùng )?(?:nhấc|nâng|bưng|giữ|đỡ) bên (?:này|kia))?[.!]")
    if not re.fullmatch(reply, words, re.I):
        if not re.fullmatch(offer, words, re.I) or re.search(
                r"\b(?:đã|vừa|đang|sẽ|sắp|định|rồi|chưa|không|nhưng|sau đó)\b", normalized(words)):
            return None
    return prefix, WrittenDialogue(kind="dialogue", speaker=speaker, text=words[0].upper() + words[1:])


def _reported_lines(actions, cast):
    lines = {}
    for index, action in enumerate(actions[:-1]):
        if request := direct_permission(action, cast) or _family_exchange(action, cast):
            lines[index] = request
            continue
        # A named listener is part of the speech cue. Parse the request once, before the lift.
        addressed = re.fullmatch(
            r"(\w+(?: \w+){0,3}) (?:nói với|đáp lại lời) (\w+(?: \w+){0,3}) rằng "
            rf"({TIMED_LIFT.pattern}|(?:bố|ba|cha|mẹ|con) (?:(?:giúp|phụ) (?:con|mẹ|ba|cha|bố) )?"
            r"(?:nhấc|nâng|bưng|giữ|đỡ) [^,:;.!?]+ (?:nhé|nào|đi|với (?:mẹ|bố|ba|cha|con))[.!?])",
            unicodedata.normalize("NFC", action), re.I)
        if (addressed and len(cast) == 2 and normalized(addressed[1]) != normalized(addressed[2])
                and {normalized(addressed[1]), normalized(addressed[2])} == set(map(normalized, cast))):
            words = addressed[3]
            if re.match(r"(\w+) (?:giúp|phụ) \1\b", normalized(words)):
                continue
            if re.search(r"\b(?:đã|vừa|đang|sẽ|sắp|định|chuẩn bị|không|chưa|muốn|hôm qua)\b", normalized(words)):
                continue
            action = f"{addressed[1]} nói: {words[0].upper() + words[1:]}"
        speech = re.fullmatch(r"(.+?)\s+(?:(?:và|rồi) )?(?:cất tiếng )?(?:nói|hỏi|đáp|trả lời)\s*:\s*(.+)", action, re.I)
        if speech and (LIFT_COUNT.fullmatch(speech[2]) or _count_reply(speech[2])
                       or FAMILY_REPLY.fullmatch(speech[2])):
            if re.search(r"\b(?:định|muốn|sẽ|chưa|không|sắp|chuẩn bị|nhờ)\b", normalized(speech[1])):
                continue
            # Waiting to speak is not a cue. Waiting, then speaking is.
            if re.search(r"\b(?:đợi|chờ) (?:cất tiếng )?(?:nói|hỏi|đáp|trả lời)\s*:", action, re.I):
                continue
            # Keep an independent gesture or a glance at the prop. Only a named
            # listener has to match the other member of this exchange.
            gaze = re.search(r"\b(?:nhìn(?: sang| lên)?|quay sang(?: nhìn)?) (.+?)(?= (?:và|rồi|một|trong)\b|$)",
                             speech[1], re.I)
            if (gaze and normalized(gaze[1]) not in FAMILY
                    and (gaze[1][0].isupper() or re.match(r"(?:ông|bà|anh|chị|cô|chú) ", gaze[1], re.I))):
                actor = _leading_actor(speech[1], cast)
                if not any(name != actor and normalized(name) == normalized(gaze[1]) for name in cast):
                    continue
        words = None
        if not speech:
            cue = re.fullmatch(r"(.+?) (?:(?:và|rồi) )?(?:nói|đáp|bảo|trả lời), (.+)", action, re.I)
            if cue and (LIFT_COUNT.fullmatch(cue[2]) or _count_reply(cue[2])):
                speech = cue
                words = cue[2]
        if not speech:
            # Unquoted family imperatives, not indirect statements like "nói mẹ đã về".
            speech = re.fullmatch(
                r"(.+?)\s+(?:(?:và|rồi) )?(?:nói|bảo|đáp|trả lời),? ("
                r"(?:(?:bố|ba|cha|mẹ|con) (?:giữ|đỡ|nhấc|nâng|bưng) [^,:;.!?]+ giúp (?:con|bố|ba|cha|mẹ)|"
                r"(?:bố|ba|cha|mẹ|con) [^,:;.!?]+ "
                r"(?:cùng lúc|đi để (?:bố|ba|cha|mẹ|con) (?:nhấc|nâng|bưng) cùng|nhé|đi|nào|nhé (?:con|bố|ba|cha|mẹ) (?:nhấc|nâng|bưng) cùng)"
                rf")[.!?]|{FAMILY_REPLY.pattern}|{DIVIDED_LIFT.pattern})", action, re.I)
            if not speech or re.search(r"\b(?:định|muốn|sẽ|chưa|không|sắp|chuẩn bị|nhờ)\b", normalized(speech[1])):
                continue
            # Permission has its own stricter speaker/listener check above.
            if re.match(r"(?:bố|ba|cha|mẹ) cho (?:phép )?con\b", normalized(speech[2])):
                continue
            if re.search(r"\b(?:đã|vừa|đang|sẽ|sắp|định|chuẩn bị)\b", normalized(speech[2])):
                continue
            words = speech[2][0].upper() + speech[2][1:]
        lead = speech[1].rstrip(",")
        speaker = _leading_actor(lead, cast)
        reply = words and FAMILY_REPLY.fullmatch(words)
        if (words and (reply or "," in action or " giúp " in normalized(words))
                and speaker and normalized(lead) != normalized(speaker)):
            other = next((n for n in cast if n != speaker), None)
            # Validate the gaze before a nod, retaining the whole gesture for the script.
            facing = re.sub(r" (?:và|rồi) (?:khẽ )?gật đầu$", "", lead, flags=re.I) if reply else lead
            if not (other and _faces(facing, speaker, other)) and not re.fullmatch(
                    rf"{re.escape(speaker)} (?:khẽ )?gật đầu", lead, re.I):
                continue
        ambiguous = any(normalized(lead).endswith(" " + normalized(other)) and
                        not re.search(r"\b(?:nhìn|sang|về|với|cạnh) " + re.escape(normalized(other)) + "$", normalized(lead))
                        for other in cast if other != speaker)
        if not speaker or ambiguous:
            raise SceneSourceConflict("Hãy ghi rõ người nói trước câu thoại trong dàn cảnh.")
        prefix = "" if normalized(lead) == normalized(speaker) else lead + "."
        lines[index] = prefix, WrittenDialogue(kind="dialogue", speaker=speaker, text=words or speech[2])
    return lines


COUNT_REPLY = re.compile(
    r"(?:được(?: chứ| rồi)?|ừ|vâng|dạ), (con|mẹ|ba|bố|cha) (?:cứ )?đếm đi rồi "
    r"(?:mình|ta|cả hai) cùng (nhấc|nâng|bưng)(?: lên)?[.!]", re.I)


SHORT_COUNT_REPLY = re.compile(
    r"(?:(?:được(?: rồi)?|ừ|vâng|dạ), )?(con|mẹ|ba|bố|cha) (?:cứ )?(?:đếm|hô) đi(?: để (?:mẹ|ba|bố|cha|con) (nhấc|nâng|bưng) cùng)?[.!]", re.I)


def _count_reply(text):
    return COUNT_REPLY.fullmatch(text) or SHORT_COUNT_REPLY.fullmatch(text)


def _agreement_turns(reported, moves, at, cast, addresses, *, one):
    """Keep the spoken count in the script, but outside the two-turn negotiation."""
    replies = [(i, line, m) for i, (_, line) in reported.items() if (m := _count_reply(line.text))]
    signals = [(i, line, m) for i, (_, line) in reported.items() if (m := LIFT_COUNT.fullmatch(line.text))]
    if not replies and not signals:
        return reported
    error = "Xác nhận cách phối hợp, để đúng người đếm một lần rồi hai người mới cùng nhấc."
    counts = []
    for i, move in enumerate(moves):
        count = re.fullmatch(r"(.+?) đếm (?:đến ba|một, hai, ba|một hai ba)[.!]", move, re.I)
        if not count:
            count = re.fullmatch(
                r"(.+?) đếm đến ba và (?:cả hai|hai người) cùng siết tay vào (?:vành|mép|hai bên) [\w -]+[.!]",
                move, re.I)
        if count:
            # A grip can share the counter's beat. Require the same named actor twice.
            lead = normalized(count[1])
            grip = re.fullmatch(r"(.+?) siết (?:chặt )?(?:ngón )?tay vào [^,.!?]+ (?:và|rồi) \1", lead)
            counts.append((i, grip[1] if grip else lead))
    # In an open exchange "cứ đếm đi" alone may grant permission without fixing a cue.
    if not one and not signals and not counts and all(not m[2] for _, _, m in replies):
        return reported
    if len(replies) != 1 or len(signals) + len(counts) != 1:
        raise SceneSourceConflict(error)
    index, reply, promise = replies[0]
    if index + 2 != at or normalized(promise[1]) != addresses.get(reply.speaker):
        raise SceneSourceConflict(error)
    expected = normalized(promise[2] or "")
    if promise.re == SHORT_COUNT_REPLY and expected in {"nhấc", "nâng"}:
        expected = r"(?:nhấc|nâng)"
    if signals:
        number, line, signal = signals[0]
        counter, verb = line.speaker, normalized(signal[1])
        if expected and not re.fullmatch(expected, verb):
            raise SceneSourceConflict(error)
    else:
        number, counter = counts[0]
        verb = expected or r"(?:nhấc|nâng|bưng)"
    other = next(name for name in cast if name != reply.speaker)
    if number != at - 1 or normalized(counter) != normalized(other):
        raise SceneSourceConflict(error)
    first, second = map(re.escape, cast)
    together = (rf"(?:cả hai|họ|hai (?:người|mẹ con|ba con|bố con|cha con)|"
                rf"{first} và {second}|{second} và {first})")
    if not re.match(rf"{together} (?:cùng )?(?:dùng lực )?{verb}\b", moves[at], re.I):
        # Two complementary actions in a single beat must account for both actors.
        split = any(re.fullmatch(
            rf"{re.escape(a)} {verb} (?:bổng )?một bên trong khi {re.escape(b)} "
            r"(?:kéo|đẩy|đỡ) (?:phần )?(?:đáy|mép|bên kia) qua [\w -]+[.!]", moves[at], re.I)
            for a, b in (cast, cast[::-1]))
        if not split:
            raise SceneSourceConflict(error)
    return {i: pair for i, pair in reported.items() if i != number}


def _check_joint_lift(rules, position, cast, moves):
    """Compare an authored joint lift with physical beats only, in the same scene."""
    from app.application.scene_evidence import SCENE_PREFIX
    from app.application.scene_observations import collect

    names = tuple(map(normalized, cast))

    def lifts(line):
        return {b.item for b in collect(line, position + 1, names, "action", None)
                if b.after == "lifted" and len(b.actors) == 2}

    required = set()
    for rule in rules:
        for line in sentences(normalized(rule)):
            body = SCENE_PREFIX.sub("", line).removeprefix("sau đó ")
            if re.match(r"^(?:hai (?:người|mẹ con|bố con|cha con)|cả hai|họ) (?:cùng )?(?:nhấc|nâng|bưng) ", body):
                required.update(lifts(body))
    if required:
        performed = set().union(*(lifts(line) for line in moves if line))
        if missing := sorted(required - performed):
            raise SceneSourceConflict(f"Cần hai người thực sự nhấc {missing[0]} sau khi thống nhất.")


def check_coordination(texts, position, scene, rules=()):
    # Count the actual lift, not its mention in a request to lift.
    if not any("thống nhất" in normalized(t) for t in texts):
        return
    actions, cast = sentences(scene.action), cast_names([scene])
    reported = _reported_lines(actions, cast)
    markers = {i for i, line in enumerate(actions) if SPOKEN_COORDINATION.fullmatch(line)}
    moves = ["" if i in markers else reported[i][0] if i in reported else line for i, line in enumerate(actions)]
    if len(cast) == 2 and requires_agreement(texts, position):
        _check_joint_lift(rules, position, cast, moves)
    cutoff = agreement_before_moving(texts, position, moves, range(len(moves)))
    if not cutoff:
        if requires_agreement(texts, position) and any(
                _count_reply(line.text) or LIFT_COUNT.fullmatch(line.text) for _, line in reported.values()):
            raise SceneSourceConflict("Cần có động tác nhấc chung sau hiệu lệnh.")
        return
    at, = cutoff
    if markers and (reported or max(markers) >= at):
        raise SceneSourceConflict("Giữ một nhịp thỏa thuận trước hành động, không lặp lại phần đã nói.")
    # An unspecified exchange can still be written later. A request answered
    # only by a nod already describes the exchange and omits its second voice.
    if not reported and not markers and at >= 2 and proposed_lift(actions[at - 2]):
        response = normalized(actions[at - 1])
        speaker = _leading_actor(response, cast)
        gesture = r"(?:im lặng (?:rồi )?)?(?:khẽ )?gật đầu(?: đồng ý(?: với [\w ]+)?)?[.!]?"
        if speaker and re.fullmatch(gesture, response[len(normalized(speaker)):].strip()):
            raise SceneSourceConflict("Cần lời xác nhận của người thứ hai trước khi cùng nhấc, ngoài cử chỉ gật đầu.")
    if not reported and not any(re.search(
            r"\b(?:nói với|đáp lại lời) .+? rằng (?:mẹ|ba|bố|cha|con) (?:nhấc|nâng|bưng|giữ|đỡ)\b",
            normalized(line)) for line in actions):
        return
    one = any(applies(line, m.start(), position) for text in texts for line in sentences(normalized(text))
              if (m := re.search(r"\b(?:một|1) lượt\b[^.!?]*thống nhất", line)))
    if len(cast) != 2:
        raise SceneSourceConflict("Cần ghi rõ hai người tham gia thỏa thuận.")
    voices, addresses = _family_roles(cast, texts, {}, {})
    reported = _agreement_turns(reported, moves, at, cast, addresses, one=one)
    pair = [item for i, item in reported.items() if i < at][-2:]
    if len(pair) != 2 or (one and len(reported) != 2):
        raise SceneSourceConflict("Cần lời đề nghị và xác nhận của hai người trước lúc chuyển vật.")
    (_, first), (gesture, second) = pair
    nod = bool(re.fullmatch(re.escape(second.speaker) + r" (?:khẽ )?gật đầu\.", gesture, re.I))
    if (first.speaker == second.speaker or re.search(r"\blắc đầu\b", gesture, re.I)
            or not agreement_words(normalized(first.text), None, moves[at])
            or not agreement_words(normalized(second.text), normalized(first.text), moves[at],
                                   nod=nod, address=addresses.get(second.speaker))):
        if (first.speaker != second.speaker and re.fullmatch(
                r"(?:mẹ|ba|bố|cha|con) giữ (?:chặt )?[\w ]+ bên (?:này|kia) nhé[.!]?", normalized(second.text))):
            raise SceneSourceConflict(
                "Cần lời đề nghị và xác nhận của hai người trước lúc chuyển vật. "
                "Trong cùng lượt đáp, nói rõ đồng ý trước chỉ dẫn cách giữ. Không thêm lượt thoại.")
        raise SceneSourceConflict("Cần lời đề nghị và xác nhận của hai người trước lúc chuyển vật.")
    for _, line in reported.values():
        address = addresses.get(line.speaker)
        reply = FAMILY_REPLY.fullmatch(line.text)
        if (wrong_voice(line.text, voices.get(line.speaker), address)
                or (reply and address and normalized(reply["address"]) != address)):
            raise SceneSourceConflict("Lời thoại trong dàn cảnh trái cách xưng hô đã chốt.")


def _authored_speech(actions, cast, voices, reported):
    lines = {}
    for index, action in enumerate(actions[:-1]):
        if not (speaker := _leading_actor(action, cast)):
            continue
        words = action[len(speaker):].strip()
        prefix = ""
        if attached := re.fullmatch(r"([^,;.!?]+?) (?:rồi|và) (.+)", words, re.I):
            if (not PERMISSION.fullmatch(words) and PERMISSION.fullmatch(attached[2])
                    and not re.search(r"\b(?:muốn|định|chưa|không|sắp|sẽ)\b", normalized(attached[1]))):
                prefix = f"{speaker} {attached[1]}."
                words = attached[2]
        if request := PERMISSION.fullmatch(words):
            parent, task = normalized(request[1]), request[2]
            listener = next((n for n in cast if n != speaker), "")
            title = "bà" if parent == "mẹ" else "ông"
            # Resolve an indirect request only when both roles and the addressee are explicit.
            if (len(cast) == 2 and voices.get(speaker) == "con" and voices.get(listener) == parent
                    and normalized(listener).startswith(title + " ") and _faces(prefix[:-1], speaker, listener)):
                task = re.sub(rf"\b(hồi|lúc|khi|thuở) {title}(?= (?:còn|mới|vừa|đang|đã|chưa)\b)",
                              rf"\1 {parent}", task, flags=re.I)
            text = f"{request[1].capitalize()} cho {voices.get(speaker, 'con')} {task} được không?"
        elif normalized(words) == "đồng ý.":
            text = "Ừ."
        else:
            continue
        line = WrittenDialogue(kind="dialogue", speaker=speaker, text=text)
        if prefix:
            reported[index] = prefix, line
        else:
            lines[index] = line
    return lines


def _joint_part(action, actor, cast, addresses):
    """‘Để’ can explain the same person's purpose. Require the partner as the next subject."""
    other = next(name for name in cast if name != actor)
    parts = re.split(r" để ", action[len(actor):].strip(), maxsplit=1, flags=re.I)
    if len(parts) != 2:
        return None
    purpose = normalized(parts[1])
    for subject in (other, addresses.get(actor)):
        if subject and purpose.startswith(normalized(subject) + " "):
            activity = purpose[len(normalized(subject)) + 1:]
            if WORK.match(activity) or re.match(r"(?:đỡ|cầm) ", activity):
                return CONTRIBUTION.fullmatch(parts[0])
    return None


def _cooperation_exchange(lines, lead):
    actor, verb, prop = lead["speaker"], lead["verb"], lead["prop"]
    references = {f"{verb} {word}" for word in (prop, "đầu", "bên", "chỗ")}
    opening = next((line for line in lines if line["speaker"] == actor
                    and (work := set(WORK_PHRASE.findall(normalized(line["text"]))))
                    and work <= references and len(sentences(line["text"])) == 1), None)
    if opening is None:
        if not lead["line"]:
            return []
        opening = {"kind": "dialogue", "speaker": actor, "text": lead["line"]}
    reply = next((line for line in lines if line["speaker"] != actor
                  and ACKNOWLEDGEMENT.fullmatch(normalized(line["text"]))), None)
    return [opening, reply] if reply else [opening]


def _speech_roles(proposal, cast, brief):
    voices = speaker_voices(proposal, cast)
    addresses = speaker_addresses(proposal, cast, voices)
    return _family_roles(cast, brief, voices, addresses)


def _family_roles(cast, brief, voices, addresses):
    for child, parent in (cast, cast[::-1]):
        pattern = re.compile(r"\b" + re.escape(normalized(child)) + r"\s+" + FAMILY_CALL.pattern)
        terms = {match[1] for text in brief for match in pattern.finditer(normalized(text))}
        relationship = rf"\b{re.escape(normalized(parent))},? (?:là )?(ba|bố|mẹ|cha) (?:của )?{re.escape(normalized(child))}\b"
        terms.update(m[1] for text in brief if (m := re.search(relationship, normalized(text))))
        if len(terms) == 1:
            term = terms.pop()
            voices.setdefault(child, "con")
            voices.setdefault(parent, term)
            addresses.setdefault(child, term)
            addresses.setdefault(parent, "con")
    return voices, addresses


def _cue_options(action):
    text = normalized(action.split(",", 1)[0])
    if re.search(r"\b(?:dừng tay|thả tay|buông lực|ngẩng mặt|đặt mẩu nến|đặt chiếc áo đã khâu)\b", text):
        return ("breath", "rest", "ease")
    if re.search(r"\b(?:ngồi xuống|kéo ghế)\b", text):
        return ("approach", "notice", "look")
    if re.search(r"\b(?:xỏ|khâu|miết|gỡ|chà|luồn)\b", text):
        return ("focus", "near", "wrist", "steady", "quiet")
    if re.search(r"\b(?:ghì|kéo khóa|kéo thử|lấy lực|ép nắp)\b", text):
        return ("weight", "steady", "effort", "shoulders")
    return ("look", "notice", "angle", "shoulders", "quiet")


def prop_and_speaker(cue, speaker, verb):
    """A static prop can precede a separate, explicitly named speaker."""
    match = re.fullmatch(r"((?:chiếc|cái|cuốn|tấm|đôi) [\w -]+? (?:nằm|đặt|đứng|vẫn) [\w -]+?)(?:, | và )(.+)",
                         cue.rstrip(" .:"), re.I)
    if (match and not re.search(r"\b(?:hỏi|nói|cắt|định|sau khi)\b", match[1], re.I)
            and matches_closing_cue(match[2], speaker, verb)):
        return match[1], match[2]


def matches_closing_cue(cue, speaker, verb):
    """A visible gesture may introduce the reserved line without a change of subject."""
    if chair_cue(cue, speaker, verb):
        return True
    # Looking up may finish the speaker's own glance at a prop. Keep both gestures in
    # the action block. Never allow a new subject or a second speech verb in between.
    glance = re.fullmatch(
        rf"{re.escape(speaker)} nhìn (?:chiếc|cái|tấm|cuốn|mẩu) "
        rf"([\w-]+(?: [\w-]+){{0,2}}) (?:rồi|và) ngẩng đầu(?: lên)? {verb}", cue, re.I)
    if glance:
        item = glance[1]
        return (item.islower()
                and not re.search(r"\b(?:hỏi|nói|rồi|và|định|đang|khi|nếu|trả lời|mẹ|ba|cha|bố|con)\b", item))
    gesture = (r"(?:nhìn|quay|ngước|cúi|hướng) "
               r"(?:(?!(?:và|rồi|nhưng|khi|để)\b)\w+ ){0,12}\w+(?:,|,? (?:và|rồi)) ")
    tag = rf"{re.escape(speaker)} (?:{gesture})?(?:(?:(?:khẽ|nhẹ nhàng) )?cất (?:tiếng|lời) )?{verb}"
    return (bool(re.fullmatch(tag, cue, re.I))
            and len(re.findall(r"\b(?:hỏi|nói)\b", cue, re.I)) == 1)


ENGLISH_CUE = re.compile(r"(.+?) (asks|says)\s*[:,]?$", re.I)
FINAL_LINES = re.compile(r'[“"]([^”"\n]+)[”"][.!?]?\s+cut (?:right |immediately )?after (?:this|that|the) line\b', re.I)


def final_lines(text):
    # Normalize the cut instruction, keeping the author's quoted words verbatim.
    instruction = re.sub(r'([”"][.!?]?\s+)([^"“”\n]+)',
                         lambda m: m[1] + unicodedata.normalize("NFC", m[2]), text)
    lines = FINAL_QUOTE.findall(instruction)
    if bilingual_ai_enabled():
        lines.extend(FINAL_LINES.findall(text))
    return lines


def speech_cue_only(cue, cast):
    """An unfilled cue ends at a speech verb or an explicit listener."""
    cue = cue.strip(" .:")
    if bilingual_ai_enabled() and ENGLISH_CUE.fullmatch(cue):
        return True
    parts = re.split(r"\b(?:hỏi|nói)\b", cue, flags=re.I)
    if len(parts) < 2:
        return False
    tail = parts[-1].strip().removeprefix("với ")
    if not tail or any(normalized(tail) == normalized(name) for name in cast):
        return True
    if normalized(tail) in {"mẹ", "bố", "cha", "ba", "con", "con gái", "con trai", "người lạ", "người khác"}:
        return True
    # A named person outside this scene cannot take the reserved line.
    return all(word[0].isupper() and word.isalpha() for word in tail.split())


def _split_closing(action, line, cast, texts=()):
    quoted = re.search(r'[“"]' + re.escape(line) + r'[”"]', action)
    if not quoted or any(not CUT_NOTE.search(beat) for beat in sentences(action[quoted.end():].lstrip(" ."))):
        raise SceneSourceConflict("Hãy ghi câu kết nguyên văn ở cuối diễn tiến cảnh, đúng điểm cắt đã chốt.")
    before = sentences(action[:quoted.start()])
    cue = before.pop() if before else ""
    if bilingual_ai_enabled() and (spoken := ENGLISH_CUE.fullmatch(cue)):
        # Normalize only the exact cue for the existing actor and punctuation checks.
        verb = "hỏi" if spoken[2].lower() == "asks" else "nói"
        cue = f"{spoken[1]} {verb}"
    for speaker in cast:
        if pair := prop_and_speaker(cue, speaker, "hỏi" if line.endswith("?") else "nói"):
            before.append(pair[0] + ".")
            cue = pair[1]
            break
    speech = re.search(r"\b(?P<tag>(?:(?:khẽ|nhẹ nhàng) )?cất (?:lời|tiếng) )?(?:hỏi|nói)\b", cue, re.I)
    lead = cue[:speech.start()].rstrip(" ,:") if speech else ""
    lead = re.sub(r"\b(?:rồi|và)$", "", lead, flags=re.I).rstrip(" ,:")
    speaker = _leading_actor(lead, cast)
    if not speaker:
        raise SceneSourceConflict("Hãy ghi tên người nói trước câu kết để khớp với nhân vật của cảnh.")
    pull = speech and chair_cue(cue[:speech.end()], speaker, speech[0])
    if bilingual_ai_enabled() or pull:
        if len(re.findall(r'[“"]' + re.escape(line) + r'[”"]', action)) != 1:
            raise SceneSourceConflict("Chỉ dùng câu kết một lần.")
        for name in cast:
            if name == speaker:
                continue
            if any(names_another_speaker(original, line, name) for original in texts):
                raise SceneSourceConflict("Hãy giữ đúng người nói câu kết đã chốt trong brief.")
    voices, addresses = _family_roles(cast, texts, {}, {}) if len(cast) == 2 else ({}, {})
    if before and _leading_actor(before[-1], cast) == speaker and speech_cue_only(before[-1], cast):
        raise SceneSourceConflict("Hãy bỏ lời dẫn lặp trước câu kết và giữ đúng một lời dẫn.")
    if speech and (pull or speech["tag"] or speech_cue_only(cue, cast)):
        verb = "hỏi" if line.endswith("?") else "nói"
        address = normalized(cue[speech.end():]).strip(" .:").removeprefix("với ")
        listeners = {normalized(name) for name in cast if name != speaker}
        if len(cast) == 2:
            role = addresses.get(speaker)
            listeners.update({role} if role else {"con", "mẹ", "bố", "ba", "cha"})
            if "con" in listeners:
                listeners.update({"con gái", "con trai"})
        if ((address and address not in listeners)
                or not matches_closing_cue(cue[:speech.end()], speaker, verb)):
            raise SceneSourceConflict("Hãy tách rõ hành động và giữ đúng người nói câu kết.")
    if len(cast) == 2 or pull:
        for text in texts:
            if line not in text:
                continue
            match = re.search(r"\b(?:câu thoại (?:cuối|duy nhất)|câu cuối) do (.+?) (?:nói|hỏi)\b", normalized(text))
            if match and any(person != speaker and match[1] in (normalized(person), voices.get(person)) for person in cast):
                raise SceneSourceConflict("Hãy giữ đúng người nói câu kết đã chốt trong brief.")
    if normalized(lead) != normalized(speaker):
        before.append(lead + ".")
    return before, WrittenDialogue(kind="dialogue", speaker=speaker, text=line)


def plan_short_film_scene(proposal, source, target, position, *, verified_cut=False, optional=True, named_slots=False):
    script = proposal.source_screenplay
    outline = script.source_outline
    context = outline.source.context
    texts = [context.idea, *context.constraints, *(item.answer for item in context.clarifications)]
    duration = film_duration(context.idea, context.constraints)
    if duration is None and not any(SHORT.search(text) for text in texts):
        return None
    quotes = {quote for text in texts for quote in final_lines(text)}
    final = position == len(script.scenes) - 1
    authored = outline.provenance.get(f"m2:{source.id}:action", TextProvenance()).is_author_choice
    from app.application.outline_cuts import cut_instructions, unquoted
    rules = cut_instructions(context).get(str(position + 1), [])
    stops = {beat for text in rules for _, beat in NUMBERED_STOP.findall(unquoted(text))}
    if final and (authored or verified_cut) and not stops and not quotes:
        stops = {match[1] for text in context.constraints
                 if (match := FINAL_ACTION_STOP.match(unicodedata.normalize("NFC", text)))}
    if len(quotes) > 1 or len(stops) > 1:
        raise SceneSourceConflict("Brief có nhiều điểm cắt khác nhau. Hãy chốt điểm dừng cho cảnh trước khi viết.")
    if not quotes and not stops and not verified_cut and not (authored and APPROVED_CUT.search(source.keep_or_avoid)):
        return None

    cast = cast_names([source])
    closing_line = next(iter(quotes), None) if final else None
    actions, closing = (_split_closing(source.action, closing_line, cast, texts)
                        if closing_line else (sentences(source.action), None))
    cut = next(iter(stops), "")
    stop = next((cue for cue in HAND_STOPS if hand_stop_match(cue, cut)), None)
    if stop and [i for i, action in enumerate(hand_events(actions, cut)) if performed_hand_stop(stop, action)] != [len(actions) - 1]:
        raise SceneSourceConflict("Hãy đặt hành động dừng tay đã chốt ở đúng cuối diễn tiến cảnh.")
    if not actions or any('“' in action or '"' in action or any(quote in action for quote in quotes) for action in actions):
        raise SceneSourceConflict("Hãy tách hành động của cảnh và giữ câu kết ở đúng cảnh đã chốt.")

    seconds = (seconds_for(script, position, duration) if duration else
               (150 // len(script.scenes)) + (position < 150 % len(script.scenes)))
    if duration and seconds >= 60 and len(actions) == 1 and stop and not closing:
        # A lone terminal gesture cannot supply a minute of development. A short
        # deliberate hold or an action with its own setup remains valid.
        action = normalized(actions[0]).rstrip(".")
        if any(action.startswith(normalized(name) + " ") and stop.fullmatch(action[len(normalized(name)) + 1:])
               for name in cast):
            raise SceneSourceConflict("Cảnh chỉ có điểm dừng. Bạn muốn thêm diễn biến nào trước mốc "
                                      "đã chốt, hay rút ngắn cảnh? Hãy cập nhật dàn cảnh trước khi viết.")
    previous = script.scenes[position - 1].blocks if position else []
    used = {name for scene in script.scenes[:position] for block in scene.blocks if block.kind == "action"
            for name, cue in CUES.items() if cue in block.text}
    fields = {"lead_ins": (list[str], Field(
        default_factory=list, description="Một chuỗi trước từng action, tối đa reaction_slots câu. Mỗi câu mở bằng tên trong before_cast, chỉ có cử chỉ mới.",
        json_schema_extra={"minItems": len(actions), "maxItems": len(actions)},
    ))}
    fields["details"] = (list[Literal[tuple(CUES)]], Field(min_length=len(actions), max_length=len(actions)))
    entry = next((b.text for b in reversed(previous) if b.kind == "action"), "")
    seen = {name for name in cast if contains(entry, normalized(name))}
    if position and re.search(r"\b(?:cô|anh|cậu|ông|bà)\b", normalized(entry)):
        prior = cast_names([outline.scenes[position - 1]])
        if len(prior) == 1 and not re.search(r"\b(?:rời|đi khỏi|bước ra)\b", normalized(entry)):
            seen.update(name for name in cast if normalized(name) == normalized(prior[0]))
    beats = timed_beats(actions, cast, seconds, not position, final, entry, seen)
    scene_limits = source.keep_or_avoid
    instructions = proposal.instructions
    prompt = DIRECTION
    spoken_beats = {index for index, action in enumerate(actions[:-1]) if SPOKEN_COORDINATION.fullmatch(action)}
    for index in spoken_beats:
        beats[index]["reaction_slots"] = 0  # The two spoken turns occupy this beat.
        beats[index].pop("responder", None)
    # Only name playable slots. Do not invite new gestures between a cause and its instant result.
    playable = [i for i, beat in enumerate(beats, 1) if beat["reaction_slots"]]
    if named_slots and duration and 0 < len(playable) <= 12:
        for i in playable:
            beats[i - 1]["lead_in"] = f"before_{i}"
        slots = create_model("SceneLeadIns", __config__=ConfigDict(extra="forbid"),
                             **{f"before_{i}": (str, ...) for i in playable})
        fields = {"lead_ins": (slots, Field(description=(
            "Mỗi khóa chỉ chứa cử chỉ trước action tương ứng, tối đa reaction_slots câu. "
            "Để chuỗi trống nếu không cần thêm.")))}
        prompt = PERFORMANCE
    positions = []
    authored_speech = {}
    cooperation = {}
    reported = _reported_lines(actions, cast)
    silent = quiet_scene([*texts, scene_limits, instructions], position, ONLY_DIALOGUE)
    if reported and silent:
        raise SceneSourceConflict("Dàn cảnh có lời thoại tại nhịp yêu cầu im lặng. Hãy kiểm tra lại.")
    voices, addresses = _speech_roles(proposal, cast, texts) if len(cast) == 2 else ({}, {})
    if len(cast) == 2 and not silent:
        for _, line in reported.values():
            if wrong_voice(line.text, voices.get(line.speaker), addresses.get(line.speaker)):
                raise SceneSourceConflict("Lời thoại trong dàn cảnh trái cách xưng hô đã chốt.")
        authored_speech = _authored_speech(actions, cast, voices, reported)
        recording = set(recording_windows(actions))
        for index, action in enumerate(actions[:-1], 1):
            seen.update(name for name in cast if contains(action, normalized(name)))
            next_action = actions[index]
            if len(seen) == len(cast) and (index in spoken_beats or (
                optional and not authored_speech and not reported and index not in recording
            )):
                positions.append(index)
                actor = _leading_actor(next_action, cast)
                if actor and (part := _joint_part(next_action, actor, cast, addresses)):
                    verb = "giữ" if part[1].casefold() == "ghì" else part[1].casefold()
                    cooperation[str(index)] = {"speaker": actor, "verb": verb,
                                               "prop": normalized(part[2]).split()[0],
                                               "line": f"{voices[actor].capitalize()} {verb} {part[2]} nhé."
                                               if actor in voices else ""}
    required = spoken_beats.copy()
    if not required and not reported and len(cast) == 2:
        required = agreement_before_moving(texts, position, actions, positions)
    if required:
        if not required.issubset(positions):
            raise SceneSourceConflict("Thiếu vị trí cho hai người thỏa thuận trước khi phối hợp.")
        positions = sorted(required)
        cooperation = {}
    speech_context = {"speaker_addresses": addresses} if addresses else {}
    brief = texts
    for quote in quotes:
        scene_limits = scene_limits.replace(quote, "[câu kết đã giữ]")
        instructions = instructions.replace(quote, "[câu kết đã giữ]")
        brief = [text.replace(quote, "[câu kết đã giữ]") for text in brief]
    if not position and not positions and optional and (setup := opening_context(context.idea, quotes)):
        speech_context["opening_context"] = setup
    if positions:
        line = create_model("PreCutDialogueLine", __base__=DialogueTurn, speaker=(Literal[tuple(cast)], ...),
                            after_action=(Literal[tuple(positions)], ...), text=(str, Field(
                                min_length=1, max_length=240,
                                description="Chỉ ghi lời nói, xưng đúng vai. Tên người nói nằm ở speaker, không lặp tên trong lời.")))
        available = max(0, 200 - len(actions) - bool(closing) - sum(bool(prefix) for prefix, _ in reported.values()))
        fields["dialogue"] = (list[line], Field(default_factory=list, max_length=min(5 * max(1, len(required)), available)))
        speech_context = {
            "dialogue_after_action": positions, "required_coordination_after_action": sorted(required),
            "speaker_self_references": voices, "speaker_addresses": addresses,
            "cooperation": cooperation,
            "brief": brief,
        }
        prompt += (
            " Trong dialogue, tên riêng chỉ nằm ở speaker. text là lời nói tự nhiên, không có tên người nói hay cử chỉ. "
            "Chọn các lúc quan hệ thay đổi trong dialogue_after_action. after_action đếm hành động đã xong từ 1. "
            "Để người kia đáp vào đúng chỗ băn khoăn. Nếu cần, một câu về việc sắp tới đã có trong brief "
            "có thể chuẩn bị cho câu cuối. Dành một lượt khác cho lúc họ nhận sự giúp đỡ hoặc đổi cách phối hợp. "
            "Hai người đối đáp cùng after_action hoặc cách một cử chỉ ở hai vị trí liền nhau. "
            "Khi phối hợp, giữ cả hai câu cùng vị trí. Không rải độc thoại sau từng thao tác. "
            "Chỉ đề nghị việc sắp làm. Chỉ nhận xét kết quả sau khi tận mắt thấy nó. "
            "Có thể để dialogue trống nếu ánh mắt hoặc khoảng lặng đã đủ. Không kể hành động, đoán kết quả, "
            "hứa làm lại việc đã qua, giải thích tình cảm hay nói hộ đoạn kết. "
            "Xưng theo speaker_self_references, gọi người kia theo speaker_addresses. "
            "Ở vị trí có cooperation, người đó chủ động nói rõ phần việc của mình trước. "
            "Ở mỗi required_coordination_after_action, bắt buộc cả hai nói để chốt cách cầm hoặc tín hiệu. "
            "Người đề nghị nói trước, người kia xác nhận sau."
        )
    purpose = (source.purpose or source.goal).strip()
    if len(purpose) > 360 or any(normalized(quote).rstrip(".?!") in normalized(purpose) for quote in quotes):
        purpose = ""
    config = ConfigDict(extra="forbid") if "details" not in fields else None
    response_model = create_model("ShortFilmSceneDetails", __config__=config, **fields)
    request = StructuredRequest(
        stage="screenplay_generation",
        instructions=prompt,
        input_text=json.dumps({
            "allowed_cast": cast, "location": source.location, "time": source.time,
            "entry_state": entry, "scene_pacing": scene_pacing(seconds), "scene_purpose": purpose,
            "approved_beats": beats,
            "target_scene_seconds": seconds, "closing_dialogue_reserved": bool(closing),
            **({"performance_cues": list(CUES)} if "details" in fields else {}),
            "author_request": instructions, "scene_limits": scene_limits,
            **speech_context,
        }, ensure_ascii=False, separators=(",", ":")),
        response_model=response_model,
    )
    history = frozenset(gesture_key(s, cast, speech_context.get("speaker_addresses", {}))
                        for scene in script.scenes[:position] for block in scene.blocks if block.kind == "action"
                        for s in sentences(block.text))
    return ShortFilmBeats(request, actions, target.heading.strip() or source.title, closing, cast, used, seconds,
                          spoken_beats, quotes, authored_speech, reported,
                          tuple(block.text for block in previous if block.kind == "action"), history)
