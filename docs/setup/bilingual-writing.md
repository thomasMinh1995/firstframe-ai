# Kiểm tra hai lựa chọn ngôn ngữ

[Hướng dẫn viết Việt và Anh](../../README.md) · [Quy ước API](../workflow.md) · [Kết quả G2](../evaluations/writing-language/README.md)

## Thử từ một dàn cảnh đã có

1. Dùng dự án mẫu riêng với một ý tưởng tiếng Việt. Lưu dàn cảnh và một bản kịch bản. Chọn bản vừa đọc, tải PDF và giữ lại ID lần chọn.
2. Đổi **Ngôn ngữ giao diện** sang English. Nhãn và thông báo đổi tại chỗ. Nội dung, trạng thái lưu và tiếng sáng tác giữ nguyên. Kiểm tra trong lúc chờ một phản hồi và khi mở lại dự án.
3. Trong **Story idea**, chọn **Writing language → English** rồi đợi **Saved**. Mở lại kịch bản trong **Write & revise**. Nếu bản có thông tin ngôn ngữ, so **This version** với **Next request**. Chỉ yêu cầu viết khi có môi trường thử được duyệt. Đọc đề xuất, đối chiếu người nói, hành động, từ chuyên môn và câu phải giữ nguyên.
4. Thử đóng đề xuất rồi mở lại. Khi nhận sửa một câu thoại, kiểm cả khối trước và sau. Mở lịch sử, khôi phục, tải lại PDF bằng ID cũ. Chỉ chọn phiên bản mới khi đã đọc đúng bản đó. Nhãn tài liệu lấy từ phiên bản được chọn, kể cả khi giao diện vừa đổi.
5. Đổi chiều ngôn ngữ và thử **Tự nhận diện**. Với ý tưởng hiện tại tiếng Việt và kịch bản lấy từ ý tưởng tiếng Anh, kiểm dự báo **Tiếng Việt** khi làm rõ và **Tiếng Anh** khi viết cảnh. Mỗi nguồn cần đủ dài để nhận diện. Ý tưởng ngắn như “AI” cần chọn tay trước khi gọi mô hình.
6. Bắt đầu một lượt nháp riêng. Đổi giao diện trong lúc chờ. Xem tiếng đã chốt của lượt, câu hỏi, phần đã lưu và tình trạng góp ý. Quay lại đúng lượt trước khi quyết định tiếp tục hay nhận nháp.

## Phạm vi hai cờ

| Thiết lập | Cách áp dụng | Khi tắt |
| --- | --- | --- |
| `NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true` | Đặt trước khi chạy dev hoặc dựng frontend. [Compose staging](../../compose.staging.yaml) bật mặc định khi dựng. | Dựng lại frontend, kể cả ảnh Docker nếu có. Giao diện về tiếng Việt. Bộ chọn trong Chất liệu mang nhãn **Ngôn ngữ đầu ra**. Cookie và lựa chọn dự án còn nguyên. |
| `FIRSTFRAME_BILINGUAL_AI=true` | Chỉ dùng cho tiến trình backend thử nghiệm. Mặc định tắt. Lệnh đo có `--bilingual` riêng, tự đặt biến này trong phạm vi từng ca. | Bỏ biến hoặc đặt `false`, khởi động lại backend cùng phiên bản tương thích. Tắt phần thử nghiệm về prompt và kiểm nội dung. Các yêu cầu AI thông thường vẫn có thể gọi mô hình. |

Hai cờ độc lập. Cấu hình Compose staging hiện tại không truyền cờ thử nghiệm AI vào backend. API tiếp tục xác định đích cho yêu cầu mới, kiểm bản nguồn và giữ các phiên bản đã lưu khi phần thử nghiệm tắt. Người viết vẫn có thể soạn tay và tải lại PDF. Nếu cần ngừng gọi mô hình hoàn toàn, tạm dừng thao tác tạo mới và kiểm tra riêng cấu hình nhà cung cấp.

## Xử lý khi gặp lỗi

| Dấu hiệu | Việc cần làm |
| --- | --- |
| Không có dự báo từ API cũ | Hiện trạng thái chưa xác định. Giữ nội dung và lựa chọn. Nâng API trước khi dựa vào dự báo khi viết tiếp. |
| `response_language_required` | Chọn tiếng Việt hoặc tiếng Anh, đợi lưu rồi chủ động gửi lại. |
| `generated_language_mismatch` | Kiểm bước, trường và tiếng yêu cầu. Giữ phần đã lưu. Kiểm lại nguồn trước khi chủ động thử lượt mới. |
| Khung có sẵn nhưng thiếu góp ý | Đọc trạng thái và mã lỗi góp ý của lần tạo. Giữ khung hợp lệ. Không coi thiếu kết quả là đã rà soát xong. |
| Xung đột phiên bản hoặc mất kết nối | Xem bản đã lưu và trạng thái theo ID cũ trước. Không ghi đè thay đổi từ thẻ khác hoặc tự tạo yêu cầu trùng. |
| `configuration_changed` hoặc `unknown_result` | Giữ dữ liệu của lượt. So cấu hình và trạng thái lần gọi trước khi tạo lượt mới. Không sửa mã băm hoặc tự gửi lại khi chưa rõ kết quả. |

Khi bật thử nghiệm và bật ghi INFO, [bộ kiểm](../../backend/app/application/generated_language.py) ghi `writing_check` gồm bước, kết quả, đích khi biết và số đếm. Tách thống kê nhóm văn bản khỏi lỗi gọi và lượt gián đoạn. `insufficient_evidence` có thể gặp ở tên hoặc câu ngắn. Không tính các nhóm này là đã xác nhận đúng tiếng. Đối chiếu theo cấu hình, giữ riêng mã lỗi góp ý và trạng thái nguồn. Không đưa văn bản, thông tin tài khoản hoặc ID dự án vào báo cáo.

## Xác minh và quay lui

- Dùng checkout riêng, `PYTHON_DOTENV_DISABLED=1`, `AUTH_MODE=local`, SQLite và thư mục dữ liệu tạm. Trong `backend`, chạy `python -m pytest -q tests/test_bilingual_matrix.py tests/test_writing_language_recovery.py tests/test_frozen_pdf_language.py`. Các ca này dùng nhà cung cấp giả.
- Trong `frontend`, chạy `pnpm test`. Theo [CI](../../.github/workflows/checks.yml), dùng máy chủ local và Playwright với Chrome, đặt `TOUR_TEST_URL` theo cổng giao diện. Khi bật bộ chọn, chạy `node tests/ui-language.browser.cjs` và `node tests/writing-language.browser.cjs`. Sau khi dựng lại với bộ chọn tắt, chạy `node tests/ui-language.browser.cjs --disabled`.
- Trước khi cho phép ghi, thử trên bản sao dự án cũ và mới. Tắt thử nghiệm AI trên API tương thích. So khoá nguồn, sửa tay, khôi phục, tải cùng ID, so SHA-256 của PDF trong cùng môi trường phông và ảnh. Khôi phục giao diện riêng nếu cần.
- **Giữ API đọc được trường mới.** Backend ở `ff7c40a` từ chối bản ghi mới trong [kiểm tra quay lui](../evaluations/writing-language/README.md). Không xoá trường, hạ mã ghi, ghi đè lịch sử hoặc cho chạy tiếp lượt dở để vượt kiểm tra.
- Chỉ cân nhắc mở rộng khi cấu hình cụ thể qua [điều kiện G2](../plans/bilingual-workflow/giai-doan-2.md) và thử lại hành trình có đăng nhập trên staging. Khi đó kiểm cả phản hồi chậm, thiếu cấu hình, đổi tiếng giữa chừng và tải lại khi không có AI.
