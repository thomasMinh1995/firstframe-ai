# Phép thử riêng cho bước kiểm dàn cảnh

Chạy trong thư mục QA tách biệt. Dữ liệu thật, đầu ra gốc và đáp án chỉ ở đó. Dùng đúng ba mẫu `A-thu-lai`, `B-luot-1`, `B-luot-2`. Chỉ đọc các bước `outline_cut_review` từ hồ sơ lưu. Không sinh lại Story Plan hay dàn cảnh.

## Đóng băng bộ thử

1. Lấy `stage`, `parameters`, `request` của đúng một bước mỗi mẫu, kiểm ID của lượt và lưu theo khóa tên mẫu trong `samples.json`. Giữ nguyên cả chuỗi JSON bên trong `input_text`. Trước khi gọi, kiểm đúng ba trường gốc, trường của từng cảnh, lựa chọn dàn dựng và khóa theo số cảnh hoặc `final`. Mã băm khớp vẫn bị từ chối nếu gói chứa trường lạ. Kiểm độc lập `input_sha256`, `prompt_sha256`, `schema_sha256` với bản chuẩn đã lưu. Đầu vào của ba mẫu khác nhau. Prompt thực thi và schema phải giống nhau.
2. Tạo `reference.json` riêng. Mỗi mẫu có `hashes` giữ ba giá trị của bản chuẩn và `findings` ánh xạ mã lỗi đã chốt tới số cảnh từ 1. Không ghi mã lỗi vào prompt. Thêm đối chứng bằng `samples["control"], reference["control"] = make_control(samples["A-thu-lai"])` từ `scripts.outline_replay`. Đối chứng hư cấu kết thúc ngay khi con đặt bút xuống và có cùng các trường cảnh như ở ứng dụng.
3. `responses.json` theo tên mẫu. Mỗi phần tử chứa `raw_output` là văn bản model trả nguyên vẹn và `hashes` của request đã gửi. Ghi null cho văn bản nếu không có phản hồi. Mẫu thiếu được báo riêng hoặc vắng trong lượt, không tự điền kết quả mới cho lần chạy cũ.
4. Đánh giá sau khi nhận phản hồi. Dùng `reviews` trong phiếu tham chiếu theo SHA-256 của văn bản trả về UTF-8, với `grader` và `finding` là mã lỗi hoặc null nếu cảnh báo sai. Nếu người đọc nhận ra lỗi dù sai schema, thêm `scene` và `warning` boolean. Ghi nhận đó chỉ để chẩn đoán. Bộ kiểm dẫn chứng không nhận câu trả lời sai schema.

```sh
umask 077
python -m scripts.outline_replay "$RUN/samples.json" "$RUN/reference.json" "$RUN/responses.json" > "$RUN/report.json"
```

CLI chỉ đọc dữ liệu cũ. Để tích hợp lần thử riêng, dùng `replay(samples, reference, provider=provider, sample=name)` với provider cách ly. Mỗi lệnh gọi xử lý đúng một mẫu đã chọn khi cả bộ hợp lệ. Giữ hạn thực tế 180 giây ở provider. Trường timeout của request gốc có thể để null khi kế thừa. Không tự gửi lại khi lỗi. Việc gọi dịch vụ thật cần thuộc đợt kiểm có hạn mức và quyền sử dụng các mẫu tương ứng.

## Đọc báo cáo

- `originals` giữ thứ tự ba mẫu, `counts` đếm số đúng theo từng chỉ số trên các mẫu đã nạp. `unknown` đếm các trường chưa xác nhận. Đối chứng `control` độc lập, null khi chưa có phản hồi đối chứng. Không cộng vào mẫu số gốc.
- `json_parseable` và `schema_valid` tách lỗi cú pháp với lỗi kiểu dữ liệu. `grounded` gọi lại đúng bộ kiểm hiện hành với hành động, người, mục tiêu và chuyển cảnh thực. Một dẫn chứng được chấp nhận vẫn có thể nói sai vấn đề.
- Theo prompt, mỗi mẫu chỉ cần chỉ ra một lỗi chắc chắn. `detected` đòi đúng lỗi theo người đọc và đúng cảnh. `missed` báo mẫu có lỗi nhưng không chỉ đúng lỗi nào. Chưa có đánh giá hoặc lỗi truyền tải để trống khi chưa kết luận được. `false_alarm` ghi cảnh báo sai, kể cả trên đối chứng. `actionable` yêu cầu cùng lúc đúng lỗi, đúng schema và qua bộ kiểm.
- Không đánh giá model mới từ đối chứng mô phỏng. Dùng cùng bộ khóa, model, cấu hình và SHA của báo cáo cho so sánh, ghi lại thay đổi duy nhất giữa hai phiên bản.
