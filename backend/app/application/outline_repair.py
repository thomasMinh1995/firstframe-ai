"""One source-bound list of fixes per attempt, separate from provider retries."""
import re

from app.application.outline_cuts import (
    action_cut_problems, action_cuts, author_texts, has_cut_direction, lift_feedback, placement_actor, scene_action_cuts, solo_cast,
)
from app.application.opening_activity import opening_activity
from app.application.prop_location import repair_conflict
from app.application.review_opposition import normalized
from app.application.scene_count import SceneCountConflict
from app.application.scene_evidence import dependency_problem, extra_container, placement_issue, pull_count, repeated_lift
from app.application.scene_motion import motion_decisions
from app.application.scene_review import assigned_decisions
from app.application.scene_sequence import assess_outline
from app.application.screenplay_composition import sentences
from app.application.text_integrity import damaged_field


def material(scenes, links):
    return [{**s.model_dump(exclude={"id"}), "transition": links[s.id]} for s in scenes]


def same_work(before, after):
    fields = ("action", "location", "time", "characters", "transition")
    return len(before) == len(after) and all(
        normalized(a.get(k, "")) == normalized(b.get(k, "")) for a, b in zip(before, after) for k in fields)


def facts(context, scenes, links, rules, cuts, number):
    order = assess_outline(rules, author_texts(context), scenes, target=number, transitions=links)
    if order:
        yield order
    yield from motion_decisions(context, scenes, target=number, transitions=links, requirements=rules, cuts=cuts)
    yield from assigned_decisions(rules, scenes, target=number, cuts=cuts)


def targets(context, scenes, links, rules, locks, checks, message, *, reviewer=None, speaker=False, references=(),
            missing_cast=False, failures=()):
    cuts = action_cuts(locks, include_hands=True)
    total = len(scenes)
    result = []
    for n, check in enumerate(checks, 1):
        if check.verdict in {"UNCHECKED", "PASS"}:
            continue
        scene = scenes[n - 1]
        ends = scene_action_cuts(cuts, n, total)
        keep = " / ".join(ends or locks.get(str(n), []) or (locks.get("final", []) if n == total else []))
        actions = sentences(scene.action)
        items = []

        def add(code, requirement, evidence, *, field="action"):
            item = dict(code=code, field=field, requirement=requirement[:200], evidence=evidence[:160])
            if item not in items:
                items.append(item)

        entry = opening_activity(context, rules) if n == 1 else None
        if entry and (not entry.in_cast(scene) or not entry.matches(scene.action)):
            add("opening", entry.line, actions[0] if actions else "")
        hints = []
        dependency_problem(scenes, rules, n, links, idea=context.idea, references=[], hints=hints)
        for code, requirement, quote, detail in hints:
            add(code, requirement, quote)
            if detail not in message:
                message = f"{detail} {message}" if code == "movement_direction" else f"{message} {detail}"
        if damage := damaged_field(scene, links.get(scene.id, ""), author_texts(context)):
            field, evidence = damage
            add("text_damage", "Kiểm tra ký tự bất thường, giữ nguyên ý và lời tác giả.", evidence, field=field)
        if n > 1 and (conflict := repair_conflict(scenes[n-2].action, scene.action, author_texts(context))):
            requirement, evidence = conflict
            add("location", requirement, evidence)
            if requirement not in message:
                message += f" Cảnh {n}. {requirement} Kiểm lại ‘{evidence[:160]}’."
        for fact in facts(context, scenes, links, rules, cuts, n):
            if fact.verdict == "UNCERTAIN":
                # A separate, known failure is not permission to regenerate an ambiguous action.
                raise SceneCountConflict(fact.message)
            if fact.verdict == "FAIL":
                add(fact.reason, fact.requirement, fact.evidence, field=fact.field)
                if fact.message and fact.message not in message:
                    message += " " + fact.message
        if line := next((s for s in actions if has_cut_direction([s])), None):
            add("direction", keep, line)
            note = f"Cảnh {n}. Hãy bỏ chỉ dẫn viết hoặc điểm cắt khỏi phần diễn tiến."
            if note not in message:
                message += " " + note
        # A failed approach may have short-circuited the inventory check.
        for requirement in rules.get(str(n), []):
            if extra := extra_container(normalized(requirement), actions):
                position, detail = extra
                add("quantity", requirement, actions[position])
                if detail not in message:
                    message += f" Cảnh {n}. {detail}"
        # A direction and a missing placement can coexist. Check the final
        # state independently instead of stopping at the first rejected line.
        for stop in ends:
            if duplicate := repeated_lift(scene, placement_actor(stop, scene)):
                add("repeated_action", stop, duplicate)
                note = lift_feedback(n)
                if note not in message:
                    message += " " + note
            problem = placement_issue(scene, stop, author_texts(context))
            if not problem or any(v["code"] == problem.code and v["requirement"] == stop[:200] for v in items):
                continue
            add(problem.code, stop, actions[problem.line])
            if problem.message not in message:
                message += f" Cảnh {n}. {problem.message}"
        for ref in references:
            if ref.scene == n:
                add(ref.reason, ref.requirement, ref.evidence)
                if ref.message not in message:
                    message += " " + ref.message
        for requirement, item in failures:
            if item.scene == n:
                add("missing_action" if item.reason == "missing" else "review",
                    requirement, item.quote, field=item.field)
        if reviewer and reviewer.scene == n:
            quote = normalized(reviewer.evidence.strip().strip("\"'“”‘’«»")).rstrip(".!? ")
            linked = any(normalized(s).rstrip(".!? ") == quote for s in sentences(links[scene.id]))
            add("review", reviewer.requirement, reviewer.evidence, field="transition" if linked else "action")
        if n == total and speaker:
            if missing_cast:
                add("speaker", "Restore the final scene characters from the brief, including the exact "
                    "closing_speaker. Keep the speaker and cue unchanged. Do not invent names.",
                    "", field="characters")
            else:
                add("speaker", keep, actions[-1])
        only = solo_cast(locks.get(str(n), []))
        if len(only) == 1 and not scene.characters.strip():
            add("actor", f"Ghi đúng nhân vật duy nhất của cảnh là {only[0]}.", "", field="characters")
        for issue in action_cut_problems(scenes, action_cuts(locks), n, locks=locks):
            add("closing_cue", keep, actions[-1])
            if issue not in message:
                message += " " + issue
        if not items:
            add("check", keep or " ".join(rules.get(str(n), [])), "")
        result.append(dict(scene=n, keep_end=keep[:200], violations=items))
    if any(v["code"] == "closing_cue" for target in result for v in target["violations"]):
        message += " Với cảnh cần sửa mốc kết, viết riêng câu cuối, nêu người và hành động đã thực hiện."
    if any("đứng vững" in normalized(target["keep_end"]) and any(
            v["code"] in {"closing_cue", "direction"} for v in target["violations"]) for target in result):
        message += " Tả trạng thái thực tế khi vật đã đứng vững trước lúc buông tay, tránh viết thành mục đích."
    return result, message


def retry_input(data, scenes):
    """Enrich only the outbound retry. Keep the original problem for repeat detection."""
    order = data.get("attempt_order")
    targets = data.get("repair_targets", [])
    for target in targets:
        codes = {v["code"] for v in target.get("violations", [])}
        steps = []
        for violation in target.get("violations", []):
            if violation["code"] == "movement_direction":
                direction = re.search(r"\bvề phía (?:trái|phải|sáng)\b", normalized(violation["requirement"]))
                if direction:
                    steps.append(f"Viết riêng thao tác thứ hai, nêu đích {direction[0]} ngay sau vật. "
                                 "Không dùng đích làm điểm xuất phát. Giữ nguyên thao tác đầu.")
            if violation["code"] == "text_damage":
                steps.append("Viết lại câu lỗi bằng từ tiếng Việt đủ dấu. Kiểm từng chữ, không đổi hành động.")
        if "closing_cue" in codes and "đứng vững" in normalized(target.get("keep_end", "")):
            steps.append("Giữ nguyên bước chuyển và thao tác đặt vật xuống đúng nơi trước câu kết. "
                         "Trạng thái đứng vững không thay cho hành động đặt.")
        if "order" in codes and "lần thử" in data.get("handoff_feedback", ""):
            steps.append("Đưa lần thử ra trước tác động của trở ngại. Bỏ câu sai thứ tự ở vị trí cũ.")
        if "closing_cue" in codes:
            steps.append("Tìm cả cách diễn đạt tương đương với mốc cuối. Chỉ để hành động đó một lần ở cuối.")
        if codes & {"preparation", "signal"}:
            steps.append("Tách yêu cầu khỏi lời đồng ý. Giữ đúng cảnh của từng người. "
                         "Nếu có hiệu lệnh, nêu người ra hiệu và ý nghĩa trong cùng một câu.")
        if steps:
            note = f" Cảnh {target['scene']}: viết lại chuỗi sai, không chèn thêm một bản sao. " + " ".join(steps)
            data = {**data, "handoff_feedback": data["handoff_feedback"] + note}
    if not order or not any(t["scene"] == 1 for t in targets):
        return data
    # attempt_order is built only from matching author intent and approved opening.
    opening = order[0]
    actor = opening["actor"]
    attempts = opening["attempts"]
    count = pull_count(sentences(scenes[0].action), normalized(actor))
    if count is None or count == len(attempts):
        return data
    counts = dict(actor=actor, recognized=count, required=len(attempts))
    feedback = (
        f" Cảnh 1. Nhận diện được {count} lần kéo của {actor}. Viết lại đủ {len(attempts)} lần"
        " trên cùng con trượt, mỗi lần thành câu riêng có tên người kéo và động từ kéo."
        " Chỉ nắm tay kéo chưa tính là kéo. Giữ đúng thứ tự và trạng thái sau mỗi lần. "
        + " ".join([*attempts, opening["last"]])
    )
    return {**data, "handoff_feedback": data["handoff_feedback"] + feedback,
            "repair_targets": [{**t, "pull_attempts": counts} if t["scene"] == 1 else t for t in targets]}


def refusal(problem, selected, *, speaker_code=None, cast_reason=None, repeated=False, unchanged=False):
    hints = {str(t["scene"]): list(dict.fromkeys(v["code"] for v in t["violations"])) for t in selected}
    # Keep the provider's repair contract unchanged. Refine only the final refusal.
    if speaker_code:
        for codes in hints.values():
            if "speaker" in codes:
                codes[codes.index("speaker")] = speaker_code
                if speaker_code == "speaker_cast" and cast_reason:
                    codes.append(cast_reason)
    if unchanged:
        problem += " Bản sửa chưa thay đổi."
        for codes in hints.values():
            codes.append("unchanged")
    if repeated or unchanged:
        problem = "Lỗi lặp lại sau khi thử sửa. " + problem
    return SceneCountConflict(problem, outline_hints=hints)
