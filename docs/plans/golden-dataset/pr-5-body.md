Closes #318

## Phạm vi

Đo sáu ca gia đình v1 với metric v1, lưu nguồn Writer trước khi thử chỉnh. Bốn ca phát triển có dẫn chứng công khai. Hai ca kiểm cuối được giữ riêng cùng đầu ra và phiếu của chúng.

## Kiểm chứng

RED/GREEN N/A cho PR hồ sơ QA và tài liệu. Lượt QA dùng SQLite mới, Ollama qwen2.5:7b, Langfuse local ở ca công khai và API thường của FirstFrame. Giữ payload private ở thư mục local có giới hạn quyền truy cập.

Kiểm snapshot, dấu băm PDF, số quan sát Langfuse, provenance Writer và frontend. Xem kết quả, trạng thái kỹ thuật từng ca và phương pháp đo trong báo cáo bản chuẩn.

Frontend đã qua typecheck, lint, 37 bộ test, build và git diff --check. Thay đổi gồm 90 dòng tài liệu.
