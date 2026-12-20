# Bằng chứng nền và ca kiểm ngoại tuyến

[Kế hoạch](plan.md) · [Mã đã kiểm](https://github.com/thomasMinh1995/firstframe-ai/commit/941dd6397287283cbe9f87c42043568760fbc878) · 20/12/2026

## Quan sát trên backend staging

Cùng một đề bài tiếng Việt, hai nhân vật, hai cảnh, ít thoại, đích 90 giây. Mỗi cấu hình có một lần chạy bằng API trong tiến trình thử riêng, lưu dữ liệu tạm. Ba lượt đều xuất PDF. Chưa đo thời lượng diễn. Đây là ca phát triển, không dùng để xếp hạng model hay thay thế các phim gia đình trong #297.

| Lượt | Góp ý đề cương | Điểm bấm vé |
|---|---|---|
| Flash-Lite · `0eb20d9` | Hoàn tất, lưu `passed=false`. Lấy ba phần và sáu thẻ để báo quá hai cảnh. | Quầy vé |
| Kết hợp · `941dd63` | Flash-Lite cũng quy số thẻ thành số cảnh. Hoàn tất 9/9 bước, lưu `passed=false`. | Đề cương đặt trước khi vào khán phòng. Dàn cảnh và Writer đặt tại quầy. |
| Flash MINIMAL · `941dd63` | 8 bước hoàn tất, riêng `plan_review` cảnh báo `review_unavailable`. Mã tổng hợp `incomplete`. Không có góp ý để đọc lại. | Khán phòng |

Ở lượt cuối, Vertex trả HTTP 200 và `STOP` với 930 token đầu ra trên giới hạn 4.096. Bản ghi rút gọn có bốn đối chiếu, một đề xuất về ý tưởng và bốn nhãn `aligned` sau sửa. Không có toàn văn phản hồi hoặc ngoại lệ để kết luận lỗi phát sinh ở đâu. Không thấy `unsafe_suggestion` trong ba lượt.

Dùng lại dữ liệu từng lượt với hàm tại `941dd63`, `review_context` tạo lần lượt 6, 6 và 13 thẻ kể chuyện theo thứ tự bảng. Cả ba dàn cảnh có hai cảnh. `scene_count_bounds` trả `(2, 2)`, `scene_requirements` trả `{}` và `outline_cut_problem` trả `None` cho cả ba. Điều này xác nhận lỗ hổng kiểm mốc tại đầu vào Writer. Đề bài gốc có thể vẫn nằm trong ngữ cảnh khác.

## Kiểm lại bằng tình huống mới

Chạy từ `backend/` của bản sao cách ly tại SHA trên. Dùng môi trường Python có dependency backend, tắt dotenv và dùng thư mục trống cho dữ liệu thử. Lệnh chỉ gọi hàm cục bộ. Ví dụ dùng hộp và sân để kiểm quy tắc độc lập với phim mẫu. Nội dung dưới đây là dữ liệu giả.

```sh
PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local AI_PROVIDER=disabled DATASET_RECORDING=off python -B - <<'PY'
from uuid import uuid4
from app.api.schemas.projects import AuthorContext
from app.api.schemas.scenes import Scene
from app.application.draft_workflow import _review_failure
from app.application.outline_cuts import outline_cut_problem, scene_requirements
from app.application.review_failure import ReviewEvidenceError, critic_error_code
from app.application.revision_review import review_context, validate_feedback_for_publication
from app.application.scene_count import scene_count_bounds
from app.application.workflow import _card_review_schema, revision_evaluation

a = AuthorContext(idea="Lan đợi ở quầy. Trong sân, An bước vào, mở hộp rồi ngồi xuống.",
    constraints=["Đúng 2 cảnh. Cảnh đầu ở quầy, cảnh sau trong sân."],
    clarifications=[], pending_questions=[])
parts = [("Beginning", "Lan đến quầy. Lan đứng đợi."),
         ("Middle", "Lan ra sân. An bước vào."),
         ("Ending", "An mở hộp. An ngồi xuống.")]
draft = dict(title="Hộp", logline="Lan chờ An.", sections=[
    dict(title=t, content=s) for t, s in parts])
ctx = review_context(draft, None, a.ai_context(), True)
c = ctx["cards"][0]
note = dict(card_id=c["id"], related_card_id=None, decision_id="constraint-0",
    observation="Sáu thẻ ở ba phần vượt giới hạn hai cảnh.",
    comparison="mismatch", suggestion="Gộp lại còn hai cảnh.")
checks = [dict(decision_id=d["id"], card_ids=[c["id"]], draft_quote=c["text"],
    draft_comparison="aligned" if d["id"]=="idea" else "mismatch",
    draft_reason="Đếm thẻ.", suggestion_comparison="aligned",
    suggestion_reason="Giữ hai cảnh.") for d in ctx["decisions"]]
r = _card_review_schema(ctx)(reviews=[note], decision_checks=checks,
                             passed=False, rubric_scores=None)
v = revision_evaluation(r, ctx)
validate_feedback_for_publication(r.reviews[0], r.decision_checks, ctx)
print("647", sum(x["label"].startswith("Card ") for x in ctx["cards"]), v.passed)
def scene(place, action):
    return Scene(id=str(uuid4()), location=place, action=action)
print("297", scene_count_bounds(a), scene_requirements(a))
for early in (True, False):
    first = scene("Quầy", "Lan đợi ở quầy." + (" An mở hộp." if early else ""))
    last = scene("Sân", "An bước vào." + ("" if early else " An mở hộp.") + " An ngồi xuống.")
    print("early", early, outline_cut_problem(a, [first, last]))
for code in ("invalid_card", "invalid_decision", "invalid_quote", "unsafe_suggestion"):
    e = ReviewEvidenceError(code, "fixture")
    print("648", critic_error_code(e), _review_failure({"cancel_requested":False}, e, plan=True))
PY
```

## Kết quả đã kiểm ở bản nền

| Ca | Kết quả quan sát | Giới hạn kết luận |
|---|---|---|
| #647 | `647 6 False`. Nhận xét sai vượt qua kiểm chứng và làm đề cương trượt. | Phát lại phản hồi giả có cấu trúc hợp lệ. Chưa đo xác suất Gemini lặp lỗi. |
| #297 | `297 (2, 2) {}`. Cả `early True` và `early False` trả `None`. | So ở hàm kiểm dàn cảnh trước Writer. Cần thêm kiểm thử API và PDF. |
| #648 | `invalid_card`, `invalid_decision` và `invalid_quote` cùng thành `warning / review_unavailable`. Riêng `unsafe_suggestion` giữ nguyên mã. | Xác nhận mất độ chi tiết ở bước nháp. Chưa biết ngoại lệ của lần chạy Flash. |

Đây là phép đo hiện trạng trước khi triển khai. Từng PR vẫn cần ca đỏ và xanh riêng trên cùng phiên bản kiểm thử. Chỉ đưa dữ liệu giả vào Git, bỏ qua nội dung tác giả, định danh phiên và phản hồi thô.
