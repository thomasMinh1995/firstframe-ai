# PR 8 · Người cha trong lần thử chung

**#1014 · `e7649486`** · [Staging đạt](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53149267967). Tách bằng chứng trước và sau đổi chỉ dẫn Story Plan dù cùng Writer v57. Kiểm [đối chứng người và vật](../verify-story-to-pdf-p0/next-p0.md#g0-behavior-v7) trên bản đã chọn. Khi [nối nháp hai chiều với #1015](../verify-story-to-pdf-p0/next-p0.md#g0-v7-cross-sha), kiểm lại danh tính, bộ phận và số lần thử.

Refs #297

Nhánh fix/shared-task-parent từ dev tại 3c1f4759dc5c1dacadb6872f10cbc404149aa2e5.
Một PR độc lập khoảng 150 dòng. Chờ đánh giá AI riêng trước khi đóng issue.

1. Từ backend chạy `python -m pytest -q tests/test_shared_task_parent.py`.
   Trên nền, đại từ có đủ căn cứ vẫn bị chặn và hướng dẫn thiếu bước tự kiểm.
2. Chỉ nhận đại từ khi tác giả xác lập rõ cặp nhân vật và quan hệ trong hành động.
   Giữ chặn khi đổi người, vật, kết quả hoặc số lần. Không tự sửa phần giữ.
3. Chạy lại cùng lệnh, suite Story Plan, kiểm frontend và mobile với fixture.
   Dừng nếu mất mốc hoặc thêm hành động. Khi cần hoàn tác, revert PR và kiểm
   lại bản lưu chưa đổi cùng các ca chặn. Không gọi model hoặc đổi mặc định.

## Kiểm chứng ngoại tuyến

- Trước khi sửa, hai trường hợp có căn cứ vẫn yêu cầu duyệt và thiếu hướng dẫn
  kiểm lại bộ phận. Lần đầu 3 đỏ, 11 xanh. Bổ sung ca trưởng thành và trùng tên.
- Dùng cùng fixture cuối với bản xuất từ SHA nền và bản sửa. Nền 4 đỏ, 14 xanh.
  Bản sửa 18 xanh. Giữ câu cuối và phân biệt lý do unverified với thiếu hành động.
- Phát lại đầu ra planning đã lưu với mạng bị chặn. Bản gốc thiếu căn cứ về
  bộ phận vẫn chờ duyệt. Biến thể đủ căn cứ giữ một lần thử. Đổi người hoặc
  yêu cầu lặp đều dừng. Chưa đo tỷ lệ sinh đúng sau thay đổi prompt.
- Không coi ông là cha trong mọi ngữ cảnh. Cần cặp nhân vật có tên, lời giới thiệu
  và hành động liền trước rõ ràng. Cách viết ngoài phạm vi vẫn cần tác giả duyệt.
