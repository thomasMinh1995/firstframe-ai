Closes #344

Thêm CLI ngoại tuyến `python -m scripts.benchmark_diff runs.json --vary model`. Xem [hướng dẫn](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/compare-benchmark-runs-by-stage/docs/testing/benchmark-diff.md). Nhánh `feat/compare-benchmark-runs-by-stage` từ dev `69ff9df735a77fd8ac15422c8d9a95ebc0b9aad6`. Tổng 477 dòng thêm và xóa.

- Giữ mẫu thử lại và ca lỗi. Mỗi công đoạn có mã lượt, snapshot, trace, nguồn chấm, điểm dừng, chất lượng Writer, lỗi, số lần thử, thời gian, token và USD. Cấu hình thiếu hoặc sai biến được gắn cờ, không tính chênh lệch.
- Ban đầu 26 ca trượt do thiếu module. Thêm ca thử sau review cho ghép phiếu, sai tham số, lỗi kỹ thuật, dữ liệu thiếu và tách mẫu. Sau sửa đạt 36/36, nhóm liên quan đạt 101/101.
- Kiểm CLI bằng hồ sơ metric v1 hư cấu. Hai lượt giữ cấu hình có PDF. Lượt đổi model Writer bị timeout vẫn là lượt thứ ba. Đủ sáu công đoạn, thiếu một chi phí và một tổng token. Số liệu thử không dùng để xếp hạng.
- Backend 1287 đạt, bỏ qua một kiểm thử lịch sử. Frontend đạt typecheck, lint, 37 bộ, build và 48/48 ca mobile. Đã kiểm diff. Không đổi ứng dụng, hạ tầng hay dữ liệu kiểm cuối.
