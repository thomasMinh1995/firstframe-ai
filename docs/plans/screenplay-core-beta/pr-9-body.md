# PR 9 — BK-07 frontend

Panel góp ý nay hiện nhãn/quote đích chính ngay cạnh nhận xét và phân biệt card lân cận là ngữ cảnh. Tái dùng metadata và panel hiện có; nguồn cũ không gắn vào bản đang sửa.

- Nhánh `codex/ff-sb-09-feedback-reading`, base dev `494b391` sau PR #127; squash, dưới 350 dòng cộng/xóa.
- RED: test `feedback-target-reading.cjs` trên nền thất bại vì thiếu nhãn đích. GREEN cùng assertions, giữ tests nguồn/focus/buffer cũ.
- Typecheck/lint/29 suite/build/diff check đạt. Production browser 1440/390/320 px đạt nguồn, đích, focus, buffer bẩn/cũ, không tràn ngang, 0 ghi/AI; suite mới vào CI. Không đổi backend, API, dependency hoặc dữ liệu dự án.
- Clone sạch không env file; API/dự án giả. Không mở hoặc dùng DB thật. Review hình desktop/mobile đạt.
- Browser legacy nguồn/đích vẫn có lỗi đã ghi ở PR backend, không tính suite mới thay mọi hồi quy legacy. CI phải xanh đúng SHA trước merge.
- [Báo cáo](../../evaluations/bk07-quote-target-2026-11-29/frontend.md). Probe model vẫn chưa đạt, #96 mở; bỏ pilot theo yêu cầu, không ghi thành nghiệm thu.

Closes #128
