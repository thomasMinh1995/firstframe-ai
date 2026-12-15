"""Plan from the brief, freeze at outline approval, and read by source scene ID."""
import re
import unicodedata

from app.application.film_duration import target_for

ROLES = (
    r"vướng|kẹt|mắc|khựng|ngại|ngập ngừng|chần chừ|loay hoay|thử|trở ngại",
    r"chọn|quyết định|đổi|nhờ|hỏi|đề nghị|chủ động|thống nhất|thỏa thuận",
    r"đáp|cùng|nhận ra|giúp|phối hợp|gật đầu|lắc đầu|đồng ý|nhường|thấy",
    r"rồi|sau khi|sau đó|trước khi|khiến|thay vì|cuối cùng",
)
LOCK = re.compile(r"^(?:(?:ở|trong|sang) )?cảnh \w+[, :] *(?:dài |kéo dài |thời lượng |đúng )?(\d{1,4}) (giây|phút)\b(?: (\d{1,4}) giây)?", re.I)


def weight(action, purpose=""):
    beats = {s.strip() for s in re.split(r"[.!?;\n]+", unicodedata.normalize("NFC", action).casefold()) if s.strip()}
    text = ". ".join([*sorted(beats), unicodedata.normalize("NFC", purpose).casefold()])
    return 1 + min(6, len(beats)) + sum(bool(re.search(rf"\b(?:{role})\b", text)) for role in ROLES)


def allocate(duration, count, requirements, scenes=()):
    from app.application.scene_count import SceneCountConflict

    # The brief supplies the estimate. Recalculate from actual beats on approval.
    scopes = [requirements.get(str(i + 1), []) for i in range(count)]
    weights, locked = {}, {}
    for i, scope in enumerate(scopes):
        seconds = set()
        for line in scope:
            if m := LOCK.match(unicodedata.normalize("NFC", line)):
                scale = 60 if m[2].lower() == "phút" else 1
                if m[3] and (scale == 1 or int(m[3]) >= 60):
                    raise SceneCountConflict(f"Hãy kiểm lại số giây lẻ của cảnh {i+1}.")
                seconds.add(int(m[1]) * scale + int(m[3] or 0))
        if len(seconds) > 1 or 0 in seconds:
            raise SceneCountConflict(f"Hãy chốt một thời lượng hợp lệ cho cảnh {i+1}.")
        if seconds:
            locked[i] = seconds.pop()
        elif scenes:
            scene = scenes[i]
            weights[i] = weight(scene.action, ". ".join([scene.purpose, scene.goal, *scope]))
        else:
            weights[i] = weight(" ".join(scope))
    rest = duration.target - sum(locked.values())
    if rest < len(weights) or (not weights and rest):
        raise SceneCountConflict("Thời lượng các cảnh đã chốt không khớp tổng giây của phim.")
    # Reserve a second per scene. Largest remainders keep odd targets exact.
    total = sum(weights.values())
    shares = {i: divmod((rest - len(weights)) * w, total) for i, w in weights.items()}
    result = {**locked, **{i: 1 + q for i, (q, _) in shares.items()}}
    for i in sorted(weights, key=lambda i: -shares[i][1])[:duration.target - sum(result.values())]:
        result[i] += 1
    return [result[i] for i in range(count)]


def last_timed_scene(requirements):
    return max((int(k) for k, lines in requirements.items() if any(LOCK.match(unicodedata.normalize("NFC", s)) for s in lines)), default=0)


def approved_seconds(outline):
    from app.application.scene_count import scene_count_bounds
    from app.application.outline_cuts import scene_requirements

    context, scenes = outline.source.context, outline.scenes
    if not scenes or not (duration := target_for(context)):
        return {}
    requirements = scene_requirements(context)
    if len(scenes) < max(scene_count_bounds(context)[0], last_timed_scene(requirements)):
        return {}  # Autosave a partial scene list. The handoff still enforces all locked scenes.
    seconds = allocate(duration, len(scenes), requirements, scenes)
    return {s.id: n for s, n in zip(scenes, seconds, strict=True)}


def seconds_for(script, index, duration):
    budgets = getattr(script.source_outline, "scene_budgets", {})
    if not budgets:  # Existing scripts keep their original timing.
        return duration.scene_seconds(index, len(script.scenes))
    if set(budgets) == {s.source_scene_id for s in script.scenes} and sum(budgets.values()) == duration.target:
        return budgets[script.scenes[index].source_scene_id]
    return None
