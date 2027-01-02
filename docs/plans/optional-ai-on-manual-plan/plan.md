# P0 · Góp ý trên khung tự viết

Refs #1007

PR 08 · `feat/optional-ai-on-manual-plan` → `dev` tại `4323b273fcd8b3afd11291ba06ba1a52b143934b`. Dự toán 350 dòng. Xem [thân PR](pr-8-body.md) cho lệnh đỏ và xanh.

1. A02. Gieo khung tay qua API do các PR tạo khung chưa tích hợp. Một phần có chữ là đủ để gọi Critic. Thẻ trống vẫn chiếm vị trí nhưng không làm bằng chứng. Kiểm đủ 1–3 trích dẫn, sửa tay và xin lại góp ý.
2. A01. Chỉ dẫn đến Làm rõ khi cần phương án khác. Kiểm nguồn sau lưu, đọc sớm, bỏ qua, nhận đúng đề xuất và giữ lịch sử. Đối chiếu PR 03 và 05 sau tích hợp.
3. A07. Thử lỗi Critic, nguồn cũ, sai bản cuối và hai chế độ stream. Dừng nếu phát sinh lệnh ngoài yêu cầu hoặc thay đổi bản tay trước khi nhận. Không gọi dịch vụ AI thật.
4. Kiểm pytest với SQLite tạm, frontend, bàn phím và màn hình 320, 390, 1440 px. Mở PR độc lập, không merge.

Nếu phát hiện sai nguồn, ngừng nhận đề xuất, giữ bản đang sửa và đối chiếu lịch sử. Có thể hoàn nguyên commit rồi kiểm lại bản lưu, góp ý và nhận bản. Không đổi schema.

## Đối chiếu trước review

- Trên nền ban đầu, test `manual_partial` trả 502 `invalid_quote`. Hai test `card-feedback.cjs`, `streaming-checkpoint.cjs` nhận sai thẻ trắng và bản cuối thay khung tay. Sau sửa, cả ba đạt.
- `dev` chuyển tới `32b9dab23261175a4910ed670f9f3dab79d9e9cd` khi kiểm thử. Hai thay đổi về nhập PDF và kiểm dẫn chứng dàn cảnh không sửa tệp của PR 08.
- Khi tích hợp PR 02, giữ hành động lưu và dàn cảnh ở `Workspace.tsx`, dùng `ReviewPlanButton` cho cả khung và bảng góp ý từng thẻ. Kiểm lại mẫu trắng trước lần nhập đầu tiên và khung chỉ có phần kết.
- Kiểm cục bộ bằng Chrome và API tạm ở 320, 390, 1440 px. Mỗi độ rộng có hai lượt góp ý do tác giả yêu cầu, một lần làm rõ, một đề xuất có Critic lỗi. Đã kiểm giữ khung cũ, nhận đề xuất và tìm lại bản tay trong lịch sử.
