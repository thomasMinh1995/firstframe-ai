"""Check the incoming state and bind a reusable scene to its exact revision and slot."""
import re
from dataclasses import dataclass
from hashlib import sha256
from typing import Literal

from pydantic_core import to_json

from app.api.schemas.scenes import Scene
from app.application.author_evidence import passages, polarity
from app.application.author_sequence import unquoted
from app.application.prop_location import repair_conflict
from app.application.review_opposition import normalized
from app.application.scene_count import SceneCountConflict
from app.application.scene_evidence import ADJACENT, observations
from app.application.screenplay_composition import cast_names, sentences


def _contradiction(last, opening, first_events):
    item, change = last.item, last.after
    head = opening.removeprefix("chiếc ").removeprefix("cái ")
    if change in ("closed", "opened"):
        opposite = "đóng" if change == "opened" else "mở"
        return head.removesuffix(" kín") == f"{item} vẫn {opposite}"
    if change == "held" and len(last.actors) == 1:
        return any(e.after == "held" and e.item == item and len(e.actors) == 1
                   and e.actors != last.actors and head.startswith(e.actors[0] + " vẫn ")
                   for e in first_events)
    if not head.startswith(item + " vẫn nằm trên "):
        return False
    if change == "lifted":
        return True
    # Beside a support and on that same support are incompatible. A different
    # surface may itself be beside the landmark, so make no inference there.
    if change == "placed" and re.fullmatch(ADJACENT + " " + re.escape(head.partition(" vẫn nằm trên ")[2]),
                                            last.destination):
        return True
    if change == "placed" and last.destination.startswith(("lên ", "trên ", "xuống ")):
        old, new = last.destination.partition(" ")[2], head.partition(" vẫn nằm trên ")[2]
        return bool(old and new and set(old.split()).isdisjoint(new.split()))
    return False


def entry_problem(number, left, right, texts):
    """Only compare a claimed continuation. An intervening action can change the state."""
    message = f"Cảnh {number}. Kiểm lại điểm nối với cảnh {number-1}."
    pair = {normalized(getattr(scene, "time", "")) for scene in (left, right)}
    if len(pair) == 2 and pair <= {"sáng", "trưa", "chiều", "tối", "đêm"}:
        joins = ("nối tiếp ngay lập tức", "liên tục không nhảy thời gian", "cùng một thời điểm")
        if any(s in p.key and polarity(p.key.partition(s)[0]) == "affirmative" for text in texts
               for p in passages("brief", text) if not p.uncertain for s in joins):
            return message + " Giữ thời gian liên tục như yêu cầu."
        return
    if conflict := repair_conflict(left.action, right.action, texts):
        return f"{message} {conflict[0]} Kiểm lại ‘{conflict[1][:160]}’."
    if not getattr(left, "characters", ""):
        return
    first = list(observations(right, number)) if getattr(right, "characters", "") else []
    for line in sentences(right.action):
        head = normalized(unquoted(line)).rstrip(".!? ").replace(" còn ", " vẫn ", 1)
        if " vẫn " in head and not line.endswith("?"):
            # Placing an open object does not close it.
            last = {(e.item, e.after in ("closed", "opened")): e for e in observations(left, number - 1) if e.after}
            for event in last.values():
                if _contradiction(event, head, [e for e in first if e.source.text in line]):
                    return message + f" Đối chiếu ‘{event.source.text[:120]}’ với ‘{line[:120]}’."
        if any(e.after and e.source.text in line for e in first):
            return


def adjacent_problem(scenes, position, texts, written=()):
    """Check both edges of a single edit. Use written actions when available."""
    by_source = {s.source_scene_id: s for s in written if s.blocks}

    def current(index):
        scene = scenes[index]
        if index != position and (saved := by_source.get(scene.id)):
            action = ". ".join(b.text.strip() for b in saved.blocks if b.kind == "action")
            return scene.model_copy(update={"action": action})
        return scene

    for right in (position, position + 1):
        if 0 < right < len(scenes):
            if issue := entry_problem(right + 1, current(right - 1), current(right), texts):
                return issue


@dataclass(frozen=True)
class SceneCheck:
    verdict: Literal["PASS", "FAIL", "UNCERTAIN", "UNCHECKED"]
    problem: str | None
    source: str
    position: int
    content: str
    transition: str

    def restore(self, source, position):
        if self.verdict != "PASS" or self.source != source or self.position != position:
            raise SceneCountConflict(f"Cảnh {position}. Cần kiểm lại phiên bản trước khi ghép.")
        return Scene.model_validate_json(self.content), self.transition


def source_digest(proposal, data, size):
    outline = proposal.source_outline
    return sha256(to_json([proposal.source_revision, proposal.source_content, outline.id, outline.version,
                           outline.source, outline.scene_budgets, proposal.instructions,
                           data.get("target_scene_seconds"), size])).hexdigest()


def verify(proposal, data, scenes, transitions, number, *, rejected=False, resolved=None):
    from app.application.outline_cuts import outline_cut_problem

    scene, findings = scenes[number - 1], []
    issue = outline_cut_problem(proposal.source_outline.source.context, scenes, target=number,
                                transitions=transitions, decisions=findings, resolved=resolved)
    if resolved:
        findings = [d for d in findings if not resolved(d)]
    subject = [normalized(n) for n in cast_names([scene], joined=True)]
    lines = [normalized(unquoted(s)).strip(".!? ") for s in sentences(scene.action)]
    visible = any(line.startswith(name + " ") for name in subject for line in lines)
    # A filmable state can open a scene without a new performer.
    visible |= any(line.endswith((" vẫn mở", " vẫn đóng")) or " vẫn nằm trên " in line for line in lines)
    verdict = "UNCHECKED"
    if rejected or any(d.verdict == "FAIL" for d in findings):
        verdict = "FAIL"
    elif any(d.verdict == "UNCERTAIN" for d in findings):
        verdict = "UNCERTAIN"
    elif issue:
        verdict = "FAIL"
    elif visible or any(d.verdict == "PASS" and d.evidence for d in findings):
        verdict = "PASS"
    return SceneCheck(verdict, issue, source_digest(proposal, data, len(scenes)), number,
                      scene.model_dump_json(), transitions[scene.id])
