# PR 19 · Kiểm toàn luồng, quay lui và khóa bản đo

Closes #750

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/qwen-writing-compatibility` → `dev` · Sau khi squash PR 17, 18 · Nền thực hiện `b812a6ee09991556a18f1a31d52f86794aa0170f`.

## Ứng viên đã chọn trước khi mở K

- Cần cả hai cờ `FIRSTFRAME_BILINGUAL_AI` và `FIRSTFRAME_QWEN_WRITING_V2` bằng `true`, chế độ local và đúng digest Ollama. Không đổi mặc định. Gắn phiên bản kiểm 12, lựa chọn và chỉ dẫn vào cấu hình bất biến của lệnh, kiểm lại khi tiếp tục.
- [Đối chứng](pr-18-body.md) chọn `full` cho 3B, `full-guided-scene` cho 7B. Khung đầy đủ có chỉ dẫn giữ ý, làm rõ cũ, góp ý theo thẻ với kiểm xung đột cục bộ và suy ra nhãn rỗng. Trả khối thoại kèm đối chiếu bản gốc, kiểm khóa trước gửi, phạm vi, người nói và độ dài khi tạo và nhận. Chỉ thêm chỉ dẫn cảnh cho 7B ở hợp đồng cảnh chung. Đường ghép hành động riêng 7B giữ nguyên. Các nhánh thử cũ chỉ được chọn lại bằng fixture cách ly.
- V1 của PR 5 `a94727911` so với V1 trên nhánh này qua HTTP giả, L1 VI→VI, L3 VI→EN, H1 VI→VI, H2 và H3 EN→EN. Trùng 129/129 yêu cầu sau chuẩn hóa UUID giả, số lần gửi, HTTP, thứ tự bước, góp ý và sửa thoại. Hai trường cấu hình khác là `author_scene_policy` và `writer_prompt_version`. Đối chiếu hữu hạn, không đủ quy mọi thay đổi so với B0 cho V2.
- Sau squash khóa cùng SHA cho hai đợt, bộ đo PR 5, manifest từng model, schema, prompt, cấu hình và lịch đảo. Mỗi đợt có 96 hành trình × tối đa 32 lần gửi cục bộ. Theo B0 dự trù khoảng 7 giờ 25 phút máy cho hai đợt và 448 phiếu AI kể cả 32 lượt K của B0, chưa gồm phân xử. Nếu mỗi phiếu mất 2 phút thì cần gần 15 giờ đọc cộng dồn. Không tinh chỉnh sau đợt đầu.
- Quay lui bằng tắt cờ V2. Giữ cấu hình trên đề xuất đã lưu, chặn tiếp tục nháp khi cấu hình đổi. Không gửi lại tự động.

## Kiểm chứng

`python -m pytest -q tests/test_qwen_release_matrix.py tests/test_bilingual_matrix.py tests/test_frozen_pdf_language.py tests/test_saved_writing_target.py tests/test_writing_language_recovery.py tests/test_draft_release_matrix.py`

- Trên `f97c981` sáu ca mới RED do thiếu cấu hình và sai hợp đồng. Tách ca ghép cảnh riêng 7B khỏi đường chung và bổ sung phản hồi đúng schema cho provider giả. GREEN 120 ca gồm 32 cặp gốc và 32 cặp bổ sung. Kiểm lại 133 ca hồi quy và 512 phản hồi chẩn đoán, không gọi mạng.
- Chrome 16/16, tắt bộ chọn, thao tác bàn phím, API cũ, đổi tiếng khi lưu chậm, 56/56 ca mobile, điều hướng và khôi phục đúng phiên bản 320, 390 và 1440 px. API và PDF kiểm trên fixture local, phông chữ, ảnh và ID cố định. Lệnh thêm `node tests/screenplay-history-restore-link.browser.cjs`. Ghi kết quả chung, số dòng, CI và SHA ở PR liên kết #750.
