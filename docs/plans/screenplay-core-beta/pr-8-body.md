# PR 8 — BK-07 backend

Quote lấy từ card lân cận không còn được dùng để nhận xét một card đích khác chỉ vì đã liệt kê cả hai ID. Giữ lân cận được làm đích, uncertain thiếu căn cứ và hợp đồng dữ liệu cũ.

- Nhánh `codex/ff-sb-08-feedback-source`, base `dev`, squash; nền `7e42390`, phụ thuộc BK-03–06 đã merge.
- RED trên nền: `tests/test_review_quote_target.py` ban đầu 5 failed/1 passed, đều do không từ chối nguồn sai đích; GREEN cùng assertions, bổ sung API bảo toàn dữ liệu: 8 passed.
- Full backend 928 passed/1 skipped. Frontend typecheck/lint/28 suite/build và diff check đạt. Python 3.13.14, clone sạch/SQLite tạm, không env hoặc dữ liệu thật.
- Browser legacy nguồn/đích timeout trên UI chưa đổi; log giữ trong evidence, chưa tính hồi quy này đạt. BK-07 frontend sẽ kiểm đúng đường mở panel hiện tại.
- Probe bảy ca: 7 call/21,203 giây trong 28/1.800, vẫn hiểu sai điều cấm/quyền đề xuất/xung đột và quote nhầm nguồn. Không chạy xác nhận, đổi model/prompt sản phẩm hoặc nới guard. Đây là sửa liên kết nguồn, chưa nghiệm thu critic.
- Tổng additions+deletions dưới 400 dòng; số thực đối chiếu trong PR. CI phải xanh đúng SHA trước merge.
- [Báo cáo và giới hạn](../../evaluations/bk07-quote-target-2026-11-29/README.md). Bỏ pilot theo yêu cầu 29/11, không ghi đạt; #96 vẫn mở.

Closes #126
