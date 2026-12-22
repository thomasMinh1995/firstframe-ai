# PR 12 · Tách tiếng mới khỏi trích dẫn và thuật ngữ

Closes #705

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/generated-language-coverage` → `dev` · Sau khi squash PR 9–11 · Dự toán +352 / −54 = 406 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `34721c46418da4b83fe1ddd438438eb33f496f0e`.

## Phạm vi và điều kiện nhận

**Chặn sai tiếng rõ, ghi nhận phần chưa chắc. Giữ tên và câu xen tiếng có chủ ý.**

- `backend/app/application/generated_language.py`, `bilingual_story.py`, điểm kiểm trong `workflow.py`, `scene_suggestions.py` và `screenplay_writing.py`.
- Tách rõ dữ liệu nguồn với tiếng cần sinh, từ giữ nguyên và lời trích. Chấm theo từng trường và các đoạn ngắn gộp hợp lý. Giữ tín hiệu chưa rõ, chỉ chặn sai tiếng có bằng chứng. Chọn thêm tín hiệu cục bộ theo câu cho trường hợp văn bản tiếng thứ ba có bằng chứng chắc, không suy ngược từ riêng việc thiếu từ VI/EN. Chốt ngưỡng và tập đánh giá tách biệt trên dữ liệu phát triển trước khi xem K. Thêm fixture độc lập gồm tiếng thứ ba, câu xen tiếng có và không được phép, câu đúng bị che bởi trích dẫn và lời ngắn.
- Khi kiểm hai ngôn ngữ, phát hiện lỗi tiêu điểm chặn bài `writing-language.browser.cjs`. Xử lý sớm phần này của PR 17 trong `WorkspaceTools`, giữ lựa chọn mới khi bước trước đến muộn. Không thay thao tác đổi tiếng hoặc tự lưu.
- **Quay lui** — Tắt chính sách V2, giữ kiểm sai tiếng cũ và kết quả chưa chắc để đọc lại. Tránh thay ngưỡng bằng cách nhìn K.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_language_evidence.py tests/test_generated_language.py tests/test_bilingual_planning.py tests/test_bilingual_plan_feedback.py tests/test_feedback_language.py
```

- RED dự kiến — Đoạn dài sai tiếng trong nhóm bị lời trích đúng che, câu hỏi tiếng thứ ba được coi đã kiểm, tên riêng bị chặn. Kiểm trường hợp nhiều đoạn đúng tiếng nhưng một trường sai.
- GREEN cần đạt — Đoạn sai rõ bị chặn đúng bước và trường. Tên, thuật ngữ, trích hợp lệ không bị chặn. Chưa đủ căn cứ không gắn nhãn matched. Báo riêng tỷ lệ sai lọt và báo nhầm trên fixture phát triển cùng bộ kiểm cũ, đối chiếu NFC/NFD. Không bịa kết quả cho mọi tiếng thứ ba.
- Tại backend chạy `python -m scripts.audit_generated_language` trên bộ cũ, ghi rõ giới hạn của mẫu nhãn UI. Đọc đối chứng nội dung riêng.
- Trên `34721c464` RED 22 thất bại, 80 qua. GREEN 102 qua. Đã cập nhật nền sau #704. Kiểm thêm 250 ca về lời đếm, viết và ghép cảnh đều qua. Giữ điểm kiểm riêng cho phần AI viết thêm khi rút gọn ngữ cảnh.
- V2 trên 348 biến thể nội dung phát triển, sai lọt 208/240 → 0/240, chặn nhầm 0/96 ở cả hai bản, 12/12 chưa rõ, khác giữa NFC và NFD 57 → 0. Các biến thể dùng lại câu nguồn. Chưa đo G2. Phát lại 56 nhận xét cũ giữ nguyên kết quả.
- Với 772 cặp nhãn UI, script cũ nhận 590 VI, 435 EN và 519 chưa rõ. Đo cả hai đích qua lớp kiểm mới, sai lọt 519/1.544 → 504/1.544, chặn nhầm 0/1.544. Nhãn đúng nhưng chưa rõ 519 → 842 khi chấm từng câu ngắn. Nhãn UI không đại diện văn kể.
- Tín hiệu theo câu cho Pháp và Tây Ban Nha cần ít nhất 4 từ và 3 từ chức năng khác nhau, tổng số trúng chiếm ít nhất 1/3. Với chữ Hán cần ít nhất 8, ít nhất nửa số chữ cái và 2 dấu ngữ pháp khác nhau. Các tiếng khác có thể chưa rõ. Không dùng K.
- Trong bản sao local tắt dotenv, dùng SQLite và dataset tạm, provider giả. Toàn bộ backend 5629 qua, 1 bỏ qua, 7 cảnh báo. Frontend theo lockfile, kiểm kiểu, lint, 49 bộ test, build và diff sạch. Chrome 320, 390, 1440 px, bộ chọn tắt và bật, 16 tổ hợp ngôn ngữ, bàn phím, lưu chậm và 56/56 ca mobile. Kiểm thêm phục hồi câu hỏi và điều hướng di động. Khi chuyển bước đến muộn, tiêu điểm của bộ chọn ngôn ngữ sáng tác nhảy về `workspace-idea`. Ca hồi quy tái hiện trước sửa và giữ đúng `response-language` sau sửa. Kiểm lặp thêm hai lượt đủ 16 tổ hợp. Ruff trên tệp đã sửa giữ 12 cảnh báo nền, không thêm lỗi.
- Diff thực tế `+417 / −46 = 463` dòng, gồm tài liệu và kiểm thử.
- Xem [kế hoạch](plan.md) và lịch sử PR liên kết với #705 để đối chiếu head, review, CI và SHA squash trên `dev`.
