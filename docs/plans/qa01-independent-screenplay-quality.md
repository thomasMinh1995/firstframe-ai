# QA-01 — Đánh giá độc lập kịch bản, thoại Việt và ảnh

PR 15 dựa trên `origin/dev` tại `a3cde174c7037350eaeefae58d14aa42f8a4a63e`,
sau PR #147. BK-03–BK-07 đã tích hợp. HA-03 đọc và xuất đúng snapshot
kịch bản và ID ảnh đã đóng băng. QA-01 ghi bằng chứng để quyết định phần
cần giữ hoặc sửa trong phạm vi hai ca.

## Khóa đầu vào trước khi chạy

- **H01 · Đèn máy in.** Ca BK-01 đã có trong repo từ PR #115. Kiểm hồ
  sơ BK-02–BK-07 về việc dùng ca để tinh chỉnh hoặc chọn prompt. Ghi
  phạm vi đã kiểm. Nếu thiếu căn cứ hoặc phát hiện ca đã dùng, thay
  bằng một ca im lặng mới trước batch.
- **H02 · ca thoại Việt mới.** Tình huống đời thường khác cơ chế các
  ca phát triển, hai nhân vật và hai cảnh. Giữ quan hệ, cách xưng hô
  đã chốt, một lượt thoại dẫn đến hành động và một điểm còn mở.
  Giữ riêng ca đến khi khóa phiếu đọc.
- Khóa SHA, brief, câu trả lời, dàn cảnh, cảnh đầu, yêu cầu cảnh đích,
  chi tiết ảnh phải thấy, phải tránh và ngưỡng chấm. Ghi checksum. Khi
  dùng một ca để sửa, chuyển ca đó sang phát triển.

## Cách chạy

| Phần | Cách kiểm |
| --- | --- |
| Viết cảnh | Dùng helper BK-02, cùng brief, dàn cảnh và cảnh đầu đã lưu cho `4747034` và dev sau #147. Một lượt writer cho cảnh hai mỗi ca mỗi SHA. Giữ cả raw và đề xuất được app chấp nhận. |
| Sửa thoại | Một lượt `dialogue_only` qua API trên H02 đã lưu. Đọc trước/sau, kiểm người nói, hành động, chữ đã lưu và phần ngoài lựa chọn. |
| Ảnh | Một lượt M3 mỗi ca trên snapshot do người soạn viết. Chọn khoảnh khắc quan sát được từ heading và hành động. Lưu PNG, nguồn, prompt và lỗi. |
| Đọc/PDF | Kiểm bằng `selection_id`, scene ID và sketch ID. Đối chiếu chữ, thoại, thứ tự cảnh giữa PDF chữ và PDF kèm ảnh. Ghi riêng lựa chọn giữ/bỏ của người đọc. Fixture #147 kiểm ảnh đã bỏ và đường tải khi ảnh thật không dùng được. |

Trần 5 call chữ, 2 call ảnh, 25 phút và phí API 0. Khóa digest
`qwen2.5:7b` theo BK-02, nhiệt độ 0,3, ngữ cảnh 16.384 và timeout 180
giây. Dùng model, seed và tham số MFLUX đã pin trên dev. Xác minh môi
trường trước batch. Worktree sạch, SQLite/dataset/ảnh tạm,
`PYTHON_DOTENV_DISABLED=1`, không dùng `.env`. Root MFLUX tạm dùng lại
hai thư mục runtime và model cache. Mỗi yêu cầu thực hiện một lần và giữ
cả lượt timeout, lỗi schema hoặc bị guard từ chối.

## Phiếu đọc

Người đọc tiếng Việt có kinh nghiệm, độc lập với người soạn và chạy,
nhận hai bản ẩn nguồn, đảo thứ tự giữa hai ca. Khóa phiếu trước khi mở
SHA/prompt. Dùng cùng brief và cảnh đầu để đối chiếu. Riêng phép sửa
thoại, đọc cả hai vai và đoạn hành động liền kề.

| Tiêu chí | Căn cứ chấm |
| --- | --- |
| Kịch bản | Dẫn nhịp hành động, âm thanh hoặc khoảng dừng cho thấy động cơ và diễn tiến. Đối chiếu trạng thái người/đạo cụ và điểm cắt đã chốt. |
| Thoại Việt | Kiểm đúng người, quan hệ, xưng hô, tác dụng lên hành động, nhịp nói và hàm ý. H01 không áp dụng độ tự nhiên thoại. Thêm lời trái brief là lỗi kịch bản. |
| Ảnh | Kiểm cùng khoảnh khắc và các chi tiết quan sát được đã khóa. Ghi ảnh giúp hình dung gì và gây hiểu sai gì. Tách kết quả này khỏi việc gắn đúng ID. |

Một dòng mỗi tiêu chí gồm ca, mã bản, kết luận và trích đoạn/chi tiết.
Sai điều bắt buộc là Chưa đạt. Timeout, thiếu đầu ra hoặc thiếu người
đọc ghi Chưa đủ bằng chứng ở phần chất lượng. Nếu chỉ một bản đọc được,
chấm bản đó và ghi cặp thiếu đối chứng. Pilot người dùng giữ trạng thái
bỏ qua.

## Bàn giao

Ghi kết quả, lỗi và phần chưa đo trong báo cáo QA-01, kèm H02, lệnh
tái lập và checksum. Giữ evidence ngoài diff. Chạy hồi quy backend và
Chromium cho writer, thoại, góp ý, bản đọc và PDF. RED/GREEN của tài liệu
ghi N/A. Các lỗi cần sửa đi PR nhỏ riêng.

Nhánh `codex/ff-sb-15-independent-quality` từ dev, một PR báo cáo dưới
500 dòng thêm và xóa. Điền [mẫu PR 15](screenplay-core-beta/pr-15-body.md)
và squash merge vào dev khi CI đúng SHA xanh.
