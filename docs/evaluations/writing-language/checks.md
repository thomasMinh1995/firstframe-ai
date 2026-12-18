# Kiểm tra ngôn ngữ văn bản mới

Dùng [bộ kiểm đầu ra](../../../backend/app/application/generated_language.py) trong đợt thử `FIRSTFRAME_BILINGUAL_AI=true`. Mặc định tắt. Lệnh đo [hành trình](../../../backend/scripts/check_writing_language.py) có tuỳ chọn `--bilingual` để bật riêng trong lần đo. Trạng thái này thuộc cấu hình của lượt tạo nháp. Khi đổi cấu hình, kiểm lại khả năng tiếp tục trước khi gọi mô hình.

## Cách đọc kết quả

Truyền vào các trường văn bản do AI vừa tạo theo từng nhóm, chẳng hạn hành động và lời thoại. Kiểm riêng từng đoạn, nhóm đoạn dưới bốn từ và toàn trường. Giữ tên người nói, khoá JSON, nhãn, dẫn chứng có cấu trúc và nội dung tác giả ngoài phép chấm. Miễn đúng phần trích khớp nguyên văn nguồn. Một dòng thoại khớp đầy đủ câu đã đặt trong ngoặc kép ở nguồn cũng được giữ. Bước kiểm vai vẫn phải kiểm người nói.

Bản dùng để so được chuẩn hoá NFC và so chữ không phân biệt hoa thường. Mỗi mẫu cần tối thiểu bốn từ, có ít nhất ba từ khác nhau trong từ điển của tiếng được xét và số lần xuất hiện phải hơn gấp đôi tiếng kia. Mật độ tín hiệu tối thiểu là một phần ba số từ. Với tiếng Việt, mẫu đã đủ bằng chứng từ điển ở hai điều kiện đầu cũng có thể đạt nếu ít nhất một nửa số từ chứa dấu hiệu chính tả được liệt kê trong mã. Không sửa văn bản lưu.

- `vi` hoặc `en` khác đích sẽ phát sinh `generated_language_mismatch`. Mã lỗi có bước, tên trường và đích. Không gửi văn bản lỗi cho trình duyệt.
- `unknown` cho người viết đọc và quyết định. Ví dụ một tiếng gọi ngắn có thể chưa đủ bằng chứng.
- Kết quả khớp chỉ nói về dấu hiệu ngôn ngữ. Các kiểm tra trích dẫn, lựa chọn của tác giả, vai và thứ tự hành động vẫn có hiệu lực.

## Đối chiếu độc lập với mẫu dùng chỉnh ngưỡng

Đã chốt quy tắc trên 52 mẫu phát triển gồm 20 Việt, 20 Anh và 12 trường hợp không xác định. Sau đó dùng 772 cặp chuỗi giao diện từ 22 tệp tại `ff7c40a7bd6eaa5dd06acb5b00b0803cce0b558d`, giữ các cặp khác nhau có ít nhất bốn từ mỗi bên. Trong thư mục `backend`, chạy `python -m scripts.audit_generated_language` trên bản Git có commit đó. [Mã kiểm](../../../backend/scripts/audit_generated_language.py) xác minh SHA-256 của tập cặp và tính nhất quán khi tách dấu theo NFD.

| Nhãn có sẵn | Tổng | Khớp | Chưa đủ căn cứ | Nhầm sang tiếng kia |
| --- | ---: | ---: | ---: | ---: |
| Việt | 772 | 590 | 182 | 0 |
| Anh | 772 | 435 | 337 | 0 |

Có 0/1.544 chuỗi bị báo sai và 519/1.544 chuỗi chưa đủ căn cứ. Đây là kiểm tra từng chuỗi giao diện, có cả từ chuyên môn, chưa đo việc ghép trường hay chất lượng lời thoại. Đánh giá kịch bản, tỷ lệ hoàn thành và quyết định mở rộng theo [tiêu chí G2](../../plans/bilingual-workflow/giai-doan-2.md).
