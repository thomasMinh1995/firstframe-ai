# Giữ lời đếm nhịp và câu xác nhận trước khi cùng nhấc vật

Closes #658

Sửa tiếp lỗi nhận diện vai thuộc #658 sau khi #663 đã vào dev. Bổ sung đối chứng #661 sau #666. Cả hai issue gốc đã đóng. Phạm vi #319 giữ nguyên.

## Phạm vi

- `fix/distinguish-counting-from-family-address` → `dev`, nền `cca162f1aa9076141d5874810c982bf1304f4df9`.
- Khi kiểm xưng hô, phân biệt “ba” trong chuỗi đếm đầy đủ với một lần gọi ba riêng. Chỉ xử lý trên bản dùng để kiểm vai. Giữ nguyên chữ thoại, luật im lặng, vai, thời điểm nhấc và điểm cắt.
- Không đổi prompt, schema, thời gian chờ, mô hình hay công thức thời lượng. Không đẩy dữ liệu kiểm kín, trace hoặc khóa lên Git.

## Đối chứng và kiểm thử

- Trên nền, từ backend chạy `python -B -m pytest -q tests/test_scene_dialogue_timing.py -k counted`. Ba ca ghép bị từ chối vì mất cặp thoại và hai ca nhận nhầm xưng hô. 5 trượt, 13 đạt. Sau sửa 18/18 đạt. Có kiểm sai vai, đảo lượt, nói sớm, nói muộn và nói sau mốc.
- Đối chiếu Langfuse và phát lại đúng phản hồi cũ của cảnh hai *Chậu húng*. Trước lọc 5/5, sau lọc cũ Writer từ chối. Với bản sửa đạt 5/5, hai câu ở khối 2 và 3 trước khi qua ngưỡng. Sau khi đặt vững, cùng buông tay ở khối cuối. Chỉ 25 giây, thiếu 42 giây theo ngân sách cảnh. Chưa có lượt sinh mới bằng bản sửa này.
- Phát lại ngoại tuyến bằng `scripts.writer_filter_benchmark` trên dữ liệu QA riêng. Khớp toàn bộ 13 cảnh nối, 58 mốc, 13 điểm dừng, thời lượng 124–147 giây và dẫn chứng trong 6 PDF. Kiểm lại 14 phản hồi cũ, 12 phát lại và 2 bị chặn trước Writer như cũ.
- Checkout độc lập, `PYTHON_DOTENV_DISABLED=1`, SQLite và fixture tạm. 444 kiểm thử liên quan đạt. `python -B -m pytest -q` có 5.590 đạt, một bỏ qua do hợp đồng lịch sử, bảy cảnh báo Pydantic.
- Từ frontend chạy `npm ci`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. 49 bộ đạt. `npm --prefix frontend run test:browser:screenplay-mobile` đạt 56/56 ở 320 và 390 px.
- Đã rà thay đổi hành vi, giới hạn điểm cắt, bằng chứng và tài liệu. Dùng `git diff --check origin/dev...HEAD` cùng `git diff --numstat origin/dev...HEAD`. 5 tệp, thêm 102 và xóa 3 dòng, tổng 105.
