Refs #353
Refs #725
Refs #356
Refs #894

## Kết quả nghiệm thu ngày 31/12/2026

- G0 chỉ kiểm ngoại tuyến. Cả sáu đầu vào khớp trên #948 và #949. BK-07 còn lệch một nhãn mở rộng. Chưa chạy lô Gemini.
- G1 có kết quả từng phần. Chốt PDF2 theo F1 cảnh ≥ 98% mỗi phim, báo riêng precision và recall. PDF3 thiếu bộ VI/EN độc lập. PDF5 chưa có p95 hợp lệ. Còn thiếu kiểm toàn trình và hai lượt trên cùng SHA staging.
- Tách mốc P35 với P36 và giữ nguyên lịch sử. Chưa mở G2 hoặc pilot. Giữ các issue mở.

## Đối chiếu

Nhánh `docs/muc-g0-g1-acceptance` vào `dev` tại `0388888e11ebce664620b9f888a9d96e42a98fa0`. Chỉ cập nhật Markdown. RED/GREEN không áp dụng. Không gọi model, triển khai sản phẩm hoặc thay cờ.

- Kiểm `git diff --check origin/dev...HEAD`, `git diff --numstat origin/dev...HEAD` và giới hạn 499 dòng thêm + xóa.
- So lại biên bản, số đo từng mẫu, ba lần gián đoạn PDF5 và hai bảng P31. Kiểm liên kết, điểm neo, số cột và phạm vi tệp trên bản sao riêng. Không đưa phim, trace hay thay đổi local khác vào Git.
