# #367 · Niêm phong hai ca kiểm độc lập

[Bước 12 và 18 của #353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) · [Tiêu chí #367](https://github.com/thomasMinh1995/firstframe-ai/issues/367). Bước 11 đã vào dev qua #843. Hai ca A/B cũ tiếp tục là hồi quy. Không đưa dữ liệu độc lập vào bộ cũ hay bộ so thời lượng.

## Bước 12 · PR 1

[Thân PR](pr-1-body.md) · Refs #367 · `feat/seal-independent-family-film-holdouts` → `dev`, nền `f00e7101ac134c5d799a1c4980bf891e634077ce`. Dự toán 270–465 dòng. Chỉ làm công cụ QA ngoại tuyến, dữ liệu xác minh và hướng dẫn.

1. Chuẩn bị riêng hai chuyện gia đình Việt Nam mới. Không dùng ca từng tinh chỉnh, chấm thử hay lấy đầu ra model làm chuẩn. Khóa dải thời lượng, mục tiêu, mốc vào, hành động theo thứ tự, điểm dừng và trạng thái nối. Mỗi mốc có căn cứ trong brief. Khóa phần tự do và giới hạn theo từng cảnh. Dùng [phiếu v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md).
2. Chạy trên dữ liệu giả trước. Tách dữ liệu gửi ứng dụng khỏi đáp án. Mã hóa mỗi phần riêng trong vùng QA ngoài Git. Để khóa ở thư mục khác. Ghi lịch sử niêm phong và cấm ghi đè. Chỉ công bố phiên bản, ID ngẫu nhiên và SHA-256 bản mã. Không ghi dữ liệu thật vào log, CI, Langfuse hoặc lệnh chạy thử.
3. Kiểm đỏ bằng `python -m pytest -q tests/test_family_holdouts.py` khi chưa có công cụ. Kiểm xanh bằng cùng lệnh, hồi quy metric và frontend. Thử tệp hỏng, thiếu, đổi chỗ, sai bảng, sai quyền, trùng ca và rò dữ liệu trên ví dụ giả. Chỉ so byte đã mã hóa sau khi niêm phong thật.
4. Chặn sử dụng trong bước 13–17. Không sinh kịch bản, gọi Gemini, điều chỉnh prompt hay thay đổi billing. Không suy ra chất lượng từ kiểm toàn vẹn.

## Bước 18 · Chưa mở

Sau khi #355 chốt ứng viên, lập PR riêng từ dev thực tế. Khóa SHA triển khai, model từng bước, tham số, prompt, schema, bộ kiểm, phiên bản metric, dữ liệu và biên nhận toàn vẹn. Kiểm điều kiện bằng dữ liệu giả trước. Nếu chưa khóa đủ thì không mở.

QA ghi nhận một lần mở trước khi giải mã, chỉ chuyển bốn trường brief cho ứng dụng. Giữ đáp án riêng đến khi đã khóa kết quả đầu tiên. Chạy từng dự án mới đến PDF, không góp ý tay. Lưu cả lỗi và gián đoạn. Chỉ công nhận khi cả hai PDF khớp bản chọn và đạt mốc, liền mạch, chất lượng, thời lượng theo tiêu chí đã khóa. Thiếu bằng chứng thì chưa xác minh. Sau khi mở, không tính hai ca là độc lập cho thử nghiệm sau. Nếu dùng để chỉnh hệ thống, chuyển sang hồi quy.
