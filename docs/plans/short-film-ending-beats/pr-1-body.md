Closes #297

Giữ mốc hành động đã lưu khi writer phát triển phim ngắn có điểm cắt rõ. Trả đúng câu kết và người nói ở cảnh cuối.

## Kiểm chứng

- Dev \`5728f17\` tái hiện việc thiếu mốc hành động, và test chặn hồi đáp vượt điểm cắt trên bản sửa.
- Ollama \`qwen2.5:7b\` hoàn tất bốn cảnh từ dàn cảnh đã duyệt sau khi chuyển sang chi tiết diễn xuất theo từng mốc. Không nhập tay kịch bản để thay đầu ra writer.
- Bản tích hợp qua typecheck, lint, 34 suite frontend, build, 46/46 ca Chrome ở 320 px và 390 px và diff check.
- Diff thêm và xóa nằm trong ngân sách 460 dòng của plan. Đối chiếu ảnh thật và thời lượng tiếp tục trên bản QA cách ly.
