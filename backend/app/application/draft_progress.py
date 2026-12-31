"""Progress describes saved work; it never schedules model calls."""
import re
from copy import deepcopy
from hashlib import sha256
import json
from datetime import UTC, datetime

from app.api.schemas.draft_runs import WorkflowItem
from app.api.schemas.projects import ProjectResponse
from app.application.generated_language import MISMATCH
from app.application.intent_validation import CONFLICT
from app.application.language import LanguageSelectionRequired, resolve_writing_target
from app.application.story_turns import PENDING

BASE = ("analysis", "intent", "plan", "plan_review", "outline", "review", "draft")
TERMINAL = {"completed", "warning", "failed", "interrupted", "cancelled", "skipped"}


def timestamp():
    return datetime.now(UTC).isoformat()


def new_item(kind, scene_id=None):
    return WorkflowItem(
        id=f"{kind}:{scene_id}" if scene_id else kind, kind=kind, scene_id=scene_id,
    ).model_dump(mode="json")


def all_items(run):
    for item in run["workflow_items"]:
        yield item
        yield from item["children"]


def ensure_progress(run):
    if "workflow_items" not in run:
        run.update(progress_version=1, progress_revision=0, workflow_items=legacy_items(run))


def add_scenes(run, script):
    if script is None:
        return
    existing = {i["id"] for i in run["workflow_items"]}
    review = next(i for i in run["workflow_items"] if i["id"] == "review")
    reviews = {i["id"] for i in review["children"]}
    position = next(i for i, item in enumerate(run["workflow_items"]) if item["id"] == "review")
    for scene in script.scenes:
        item = new_item("write", scene.id)
        if item["id"] not in existing:
            run["workflow_items"].insert(position, item)
            position += 1
        item = new_item("review_scene", scene.id)
        if item["id"] not in reviews:
            review["children"].append(item)


def update_item(run, item_id, status, *, result=None, error_code=None, recorded=True):
    item = next(i for i in all_items(run) if i["id"] == item_id)
    if (item["status"], item["result"], item["error_code"]) == (status, result, error_code):
        return
    item.pop("evidence_warning", None)
    previous_status = item["status"]
    item.update(status=status, result=result, error_code=error_code)
    if recorded and previous_status != status:
        if status == "running" and item["started_at"] is None:
            item["started_at"] = timestamp()
        item["finished_at"] = timestamp() if status in TERMINAL else None


def complete_item(run, item_id, artifact_id=None, *, evidence_warning=None):
    item = next(i for i in all_items(run) if i["id"] == item_id)
    if item["status"] == "completed" and item["result"] and item["result"]["id"] == artifact_id:
        return
    update_item(run, item_id, "completed", result=result_ref(run, item["kind"], artifact_id))
    if evidence_warning:
        item["evidence_warning"] = evidence_warning


def result_ref(run, kind, artifact_id=None):
    return {"kind": kind, "id": artifact_id, "candidate_revision": run["candidate_revision"]}


def valid_scene(scene):
    return bool(scene.heading.strip() and scene.blocks and all(
        b.text.strip() and (b.kind != "dialogue" or b.speaker.strip()) for b in scene.blocks
    ))


def legacy_items(run):
    """Read-only evidence projection: do not invent historical success or times."""
    projected = {"workflow_items": [new_item(k) for k in BASE],
                 "candidate_revision": run["candidate_revision"]}
    for item in projected["workflow_items"]:
        item["status"] = "unknown"
    p = ProjectResponse.model_validate(run["candidate"])
    add_scenes(projected, p.screenplay)
    for item in all_items(projected):
        item["status"] = "unknown"
    def known(key, kind, artifact_id=None, status="completed"):
        update_item(projected, key, status,
                    result=result_ref(run, kind, artifact_id) if status == "completed" else None,
                    recorded=False)
    if p.analysis:
        known("analysis", "analysis", p.analysis.artifact_id)
        if run["status"] == "needs_input":
            known("intent", "intent", status="needs_input")
    if p.draft:
        known("plan", "plan")
    if p.scene_outline and p.scene_outline.scenes:
        known("outline", "outline", p.scene_outline.id)
    if p.screenplay:
        for scene in p.screenplay.scenes:
            if valid_scene(scene):
                known(f"write:{scene.id}", "write", scene.id)
        for review in p.screenplay_reviews:
            if review.status == "ready" and any(s.id == review.target_scene_id for s in p.screenplay.scenes):
                known(f"review_scene:{review.target_scene_id}", "review_scene", review.id)
        if run["status"] == "ready" and all(valid_scene(s) for s in p.screenplay.scenes):
            known("draft", "draft", p.screenplay.id)
    return projected["workflow_items"]


def public_progress(run):
    return {
        "progress_version": run.get("progress_version", 0),
        "progress_revision": run.get("progress_revision", 0),
        "workflow_items": deepcopy(run["workflow_items"]) if "workflow_items" in run else legacy_items(run),
    }


def validate_progress(run):
    for item in run["workflow_items"]:
        WorkflowItem.model_validate(item)
    ids = [i["id"] for i in all_items(run)]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate workflow item ID")
    for item in all_items(run):
        if item["status"] == "completed" and item["result"] is None:
            raise ValueError("Completed progress requires a saved result")


def end_items(run, status, code):
    ensure_progress(run)
    for item in list(all_items(run)):
        if item["status"] in {"running", "needs_input"}:
            update_item(run, item["id"], status, error_code=code)
        elif item["status"] == "pending" and status == "cancelled":
            update_item(run, item["id"], "skipped", error_code="not_run")


def candidate_edited(run, previous):
    """Refresh changed content without replaying unrelated completion milestones."""
    ensure_progress(run)
    p = ProjectResponse.model_validate(run["candidate"])
    before = ProjectResponse.model_validate(previous)
    add_scenes(run, p.screenplay)
    if p.draft and p.draft != before.draft:
        update_item(run, "plan", "completed", result=result_ref(run, "plan"))
    if p.screenplay and (before.screenplay is None or p.screenplay.scenes != before.screenplay.scenes):
        old_scenes = {s.id: s for s in before.screenplay.scenes} if before.screenplay else {}
        for scene in p.screenplay.scenes:
            if scene == old_scenes.get(scene.id):
                continue
            complete = valid_scene(scene)
            update_item(run, f"write:{scene.id}", "completed" if complete else "needs_input",
                        result=result_ref(run, "write", scene.id) if complete else None,
                        error_code=None if complete else "candidate_incomplete")
        complete = bool(p.screenplay.scenes) and all(valid_scene(s) for s in p.screenplay.scenes)
        update_item(run, "draft", "completed" if complete else "needs_input",
                    result=result_ref(run, "draft", p.screenplay.id) if complete else None,
                    error_code=None if complete else "candidate_incomplete")


def confirmed_rejection(call):
    reason = call.get("rejection")
    if "output" not in call and reason in ("unavailable", "rate_limited"):
        return reason
    return None


def invalid_review(call):
    digest = call.get("invalid_review_sha256")
    return (call.get("stage") == "evaluation" and "output" not in call and "rejection" not in call
            and isinstance(digest, str) and re.fullmatch(r"[a-f0-9]{64}", digest) is not None)


def truncated(call):
    digest = call.get("truncated_sha256")
    return (call.get("stage") == "scene_generation" and "output" not in call and "rejection" not in call
            and isinstance(digest, str) and re.fullmatch(r"[a-f0-9]{64}", digest) is not None
            and isinstance(call.get("usage"), dict) and type(call["usage"].get("output")) is int
            and call["usage"]["output"] > 0)


def unknown_call(call):
    return "output" not in call and not confirmed_rejection(call) and not invalid_review(call) and not truncated(call)


SPEAKER_LABELS = {
    "speaker_cast": "đối chiếu người nói câu cuối với danh sách nhân vật của cảnh",
    "speaker_cue": "kiểm tra lời dẫn và người nói câu cuối",
    "speaker_length": "rút gọn hành động để phần này không vượt 10.000 ký tự khi thêm câu cuối",
}


CAST_REASONS = {
    "empty_cast": "chưa có danh sách nhân vật cảnh cuối",
    "empty_speaker": "chưa ghi người nói câu cuối để đối chiếu với danh sách nhân vật",
    "cast_format": "kiểm tra cách ghi tên người nói và danh sách nhân vật cảnh cuối",
    "not_listed": "tên người nói câu cuối không có trong danh sách nhân vật cảnh cuối",
}


def _cast_reason(codes):
    if "speaker_cast" in codes:
        matches = [key for key in CAST_REASONS if key in codes]
        if len(matches) == 1:
            return matches[0]
    return None


def outline_speaker_issue(run):
    hints = run.get("outline_hints")
    if not isinstance(hints, dict):
        return None
    for scene in range(1, 7):
        codes = hints.get(str(scene))
        if isinstance(codes, list):
            for code in SPEAKER_LABELS:
                if code in codes:
                    issue = {"scene": scene, "code": code}
                    if code == "speaker_cast" and (reason := _cast_reason(codes)):
                        issue["reason"] = reason
                    return issue
    return None


def outline_message(run):
    """Expose only bounded scene numbers and known codes, never model prose."""
    if run.get("step") != "outline" or not run.get("error"):
        return None
    message = run["error"]
    # Legacy runs stored only the server's repeated-repair prefix.
    if not (run.get("source_conflict") or run.get("outline_rejected")
            or ("outline_rejected" not in run and message.startswith("Lỗi lặp lại sau khi thử sửa. Cảnh "))):
        return None
    if run.get("calls") and truncated(run["calls"][-1]):
        return "Dàn cảnh vượt giới hạn đầu ra Gemini. Đã giữ Story Plan và bỏ bản dở."
    hints = run.get("outline_hints")
    if isinstance(hints, dict):
        descriptions = {"direction": "bỏ chỉ dẫn", "missing_action": "bổ sung thao tác còn thiếu",
                        "text_damage": "kiểm ký tự bất thường",
                        "movement_direction": "kiểm hướng di chuyển", "destination": "kiểm vị trí đặt",
                        "opening": "kiểm hoạt động mở đầu", "action_sequence": "kiểm các bước hành động",
                        "preparation": "kiểm bước chuẩn bị", "signal": "kiểm tín hiệu trước khi dừng",
                        "handoff": "kiểm người nhận và thao tác tiếp theo",
                        "actor": "kiểm người thực hiện", "speaker": "kiểm người nói", **SPEAKER_LABELS,
                        "recipient": "kiểm hướng chuyển vật và người nhận", "location": "kiểm địa điểm",
                        "order": "sắp lại thao tác", "closing_cue": "giữ đúng mốc cuối",
                        "quantity": "kiểm số lượng", "review": "đối chiếu diễn tiến và nhịp nối",
                        "wrong_scene": "đưa việc về đúng cảnh", "early_action": "lùi thao tác về đúng mốc",
                        "repeated_action": "bỏ thao tác lặp", "unchanged": "bản sửa chưa thay đổi"}
        issues = []
        for i in range(1, 7):
            codes = hints.get(str(i))
            if isinstance(codes, list) and codes:
                speaker = CAST_REASONS.get(_cast_reason(codes), SPEAKER_LABELS["speaker_cast"])
                labels = [speaker if key == "speaker_cast" else label
                          for key, label in descriptions.items() if key in codes]
                issues.append(f"Cảnh {i} cần kiểm lại. " + (", ".join(labels).capitalize() + ". " if labels else ""))
        if issues:
            return "".join(issues) + "Đối chiếu thứ tự hành động và điểm dừng với Story plan."
    scene = re.match(r"^(?:Lỗi lặp lại sau khi thử sửa[.] )?Cảnh ([1-6])[.]", message)
    if scene:
        return (f"Cảnh {scene[1]} chưa qua kiểm tra dàn cảnh. "
                "Đối chiếu người thực hiện, thứ tự hành động và điểm dừng với Story plan.")
    return "Dàn cảnh chưa qua kiểm tra. Đối chiếu số cảnh và điểm dừng với Story plan."


def writing_source_key(candidate, target):
    # Answers and revision instructions can change. These four source fields cannot.
    identity = [candidate.get(k) for k in ("id", "revision", "idea", "response_language")]
    return sha256(json.dumps([*identity, target]).encode()).hexdigest()


def run_target(run, config):
    """Read a pinned command. Recover a missing code only from a verified snapshot."""
    candidate = run["candidate"]
    if (not isinstance(candidate, dict) or not isinstance(candidate.get("idea"), str)
            or candidate.get("response_language", "auto") not in ("auto", "vi", "en")
            or candidate.get("id") != run["project_id"] or candidate.get("revision") != run["source_revision"]):
        return None
    target = run.get("target_language")
    if target is None:
        if not config or config != run["config"] or not config.get("writing_target_policy"):
            return None
        try:
            target = resolve_writing_target(candidate["idea"], candidate.get("response_language", "auto"))
        except LanguageSelectionRequired:
            return None
    if target in ("vi", "en") and writing_source_key(candidate, target) == run.get("writing_source_key"):
        return target
    return None


def continuation_block(run, config):
    """Same eligibility for polling and the atomic continue claim."""
    if run["adopted_revision"] is not None:
        return "adopted"
    if run["cancel_requested"] or run["status"] == "cancelled":
        return "cancelled"
    if run.get("pending_scene"):
        return "pending_scene"
    if run.get("pending_discarded"):
        return "pending_discarded"
    if run["status"] not in {"needs_input", "partial", "failed", "interrupted"}:
        return "not_resumable"
    if (run.get("source_conflict") and run.get("step") == "plan_review"
            and (run.get("error") or "").startswith(PENDING)):
        return "pending_turn"
    if config is None:
        return "provider_unavailable"
    if config != run["config"] or ("candidate" in run and run_target(run, config) is None):
        return "configuration_changed"
    calls = run["calls"]
    limits = [p["parameters"]["max_calls"] for p in config.get("providers", [])
              if p["provider"] == "gemini" and "max_calls" in p["parameters"]]
    if any(unknown_call(c) and (limits or c["stage"] in (
        "reasoning", "planning", "scene_generation", "outline_cut_review", "screenplay_generation",
    )) for c in calls):
        return "unknown_result"
    if limits and len(calls) >= min(limits) and (
        run.get("call_limit_reached") or confirmed_rejection(calls[-1]) or invalid_review(calls[-1]) or truncated(calls[-1])
    ):
        return "call_limit"
    # A retry would replay the very same rejected responses from the durable log.
    if run.get("error_code") in (MISMATCH, CONFLICT):
        return run["error_code"]
    # Writer reserves one correction per scene, even when the provider refuses it.
    if run.get("step") == "write" and calls and calls[-1].get("repair_of") and confirmed_rejection(calls[-1]):
        script = run.get("candidate", {}).get("screenplay")
        pending = next((s for s in script["scenes"] if not s["blocks"]), None) if script else None
        if pending and pending["id"] == calls[-1].get("writer_scene"):
            return "repair_refused"
    failure = run.get("repair_failure")
    if failure and failure["revision"] == run["candidate_revision"] and run["step"] == "write":
        return "repair_unchanged" if failure["reason"] == "unchanged" else "repair_rejected"
    if run.get("outline_review_block") in ("outline_uncertain", "outline_review_invalid"):
        return run["outline_review_block"]
    if outline_message(run):
        return "outline_rejected"
    if run["original"] is not None:
        p = ProjectResponse.model_validate(run["candidate"])
        original = ProjectResponse.model_validate(run["original"])
        if (p.draft, p.screenplay) != (original.draft, original.screenplay):
            return "candidate_edited"
    return None


CONTINUE_MESSAGES = {
    "pending_discarded": "Đã bỏ cảnh chờ. Bạn có thể đọc phần đã giữ hoặc kết thúc lượt này.",
    "pending_scene": "Hãy xem lại cảnh chưa đủ căn cứ trước khi tiếp tục.",
    "repair_refused": "Dịch vụ từ chối lượt sửa duy nhất của cảnh này. Phần đã lưu vẫn được giữ.",
    "repair_unchanged": "AI đã trả lại cùng nội dung sau khi sửa. Hãy xem phần đã viết hoặc tạo lượt mới.",
    "repair_rejected": "Cảnh sau khi sửa vẫn chưa đạt yêu cầu. Hãy xem phần đã viết hoặc tạo lượt mới.",
    CONFLICT: "Phần mới viết trái với lựa chọn của tác giả. Hãy kết thúc lượt này rồi bắt đầu lượt mới.",
    MISMATCH: "Để thử lại, hãy kết thúc lượt này, kiểm tra ngôn ngữ sáng tác rồi bắt đầu lượt mới.",
    "pending_turn": "Hãy đọc và duyệt phần thân của bản đã lưu trước khi lập dàn cảnh.",
    "outline_uncertain": "Chưa đủ căn cứ xác nhận dàn cảnh. Đã giữ Story plan và chưa tự sửa.",
    "outline_review_invalid": "Không xác minh được kết quả rà dàn cảnh. Đã giữ Story plan.",
    "outline_rejected": "Bạn có thể đọc Story plan đã lưu. Để thử lại, hãy kết thúc lượt này rồi tạo lượt mới.",
    "call_limit": "Đã dùng hết số lần gọi AI của lượt này. Phần đã lưu vẫn được giữ.",
    "adopted": "Bản nháp đã được nhận vào không gian viết.",
    "cancelled": "Lượt tạo đã được yêu cầu kết thúc.",
    "not_resumable": "Lượt này không ở trạng thái có thể tiếp tục.",
    "provider_unavailable": "Chưa đọc được cấu hình AI. Phần đã tạo vẫn được giữ.",
    "configuration_changed": "Cấu hình model hoặc prompt đã đổi. Hãy tạo lượt mới; kết quả cũ vẫn được giữ.",
    "unknown_result": "Lần gọi AI chưa rõ kết quả; không gửi lại. Hãy giữ bản đã có hoặc hủy và tạo lượt mới.",
    "candidate_edited": "Bạn đã sửa candidate. Giữ bản này để đọc/nhận; tạo lượt mới nếu muốn AI viết lại theo nguồn khác.",
}
