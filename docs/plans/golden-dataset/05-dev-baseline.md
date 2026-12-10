# Plan 5 — Đo bản hiện tại trên dev và chấm lại

[Danh sách issue](README.md#5-đo-bản-hiện-tại-trên-dev-và-chấm-lại-bằng-metric-v1) · Phụ thuộc [Plan 4](04-trace-and-artifacts.md)

## Đầu ra

Bảng điểm bản chuẩn cho 6 ca, hồ sơ trace và bản trung gian, cùng đầu vào đủ để lặp phép thử Writer. Chốt kết quả này trước khi sửa Writer.

## Cách thực hiện

1. Chốt SHA `dev` thực tế cần đo, phiên bản golden dataset và metric v1. Xác minh cấu hình model, tham số và môi trường thử. Dùng dữ liệu QA cách ly với workspace đang có thay đổi.
2. Rà bằng chứng cũ của *Chiếc khóa kéo* và *Chiếc cúc áo*. Dùng lại lượt đúng phiên bản cần đo, đủ brief đã duyệt, bản trung gian, bản Writer và PDF để chấm các tiêu chí tương ứng. Nếu khác phiên bản hoặc thiếu đầu ra cần đo, chạy lại ca. Chạy các brief mới qua entry point thông thường từ brief đến PDF, lưu cả đầu ra trước duyệt và sau duyệt.
3. Ghi trace, snapshot và bản xuất theo Plan 4. Kiểm **điểm dừng từng cảnh trước**, rồi chấm các mốc còn lại. Với hai ca cũ, đối chiếu từng mốc trong **12/12** và **11/11** đã lưu. Ghi bước lệch đầu tiên, ai hoặc bước nào sửa lại, và lỗi nào còn xuất hiện ở PDF.
4. Chấm chất lượng bản hiện tại bằng metric v1. Ghi một chi tiết trong cảnh làm căn cứ cho mỗi mức chấm. Đọc diễn thử với lời thoại, thao tác và khoảng dừng để ghi khoảng thời lượng dự kiến. Ghi rõ ca có kết quả thiếu bằng chứng hoặc lỗi kỹ thuật.
5. Cố định đầu vào Writer đã duyệt của các ca so sánh. Giao báo cáo ca phát triển cho người sửa Writer. Người chấm giữ hai brief kiểm cuối, đầu ra và kết quả chấm bản chuẩn của chúng tới lúc bản nới được chốt.

## Nghiệm thu

- Sáu ca có hồ sơ cùng phiên bản metric v1, biết lượt nào được dùng lại và lượt nào chạy mới trên `dev`.
- Báo cáo ghi mốc đạt/trượt, chi tiết phần thân và câu kết, khoảng thời lượng và bước sai đầu tiên có căn cứ nếu có.
- Có đầu vào Writer chung để chạy cặp so sánh và một vấn đề được chỉ ra bằng chi tiết mà bản nới cần xử lý. [Kiểm chứng 12/12 và 11/11](https://github.com/thomasMinh1995/firstframe-ai/pull/300)

## Triển khai

- Loại QA và tài liệu. Issue #318, nhánh `evaluation/family-short-film-dev-baseline`, base `dev` `356b01d3616fb9583a0592df17b7c3afca79137a`. [PR 4](https://github.com/thomasMinh1995/firstframe-ai/pull/317) đã squash từ head `5663ead5` sau 4/4 check.
- Đo việc sinh trên runtime `47c38ce`, giữ nguyên byte trong ứng dụng backend, prompt và các requirements của lượt thử tại `356b01d`. Hai ca hồi quy có brief khớp từng trường, mã Story Plan và dàn cảnh tương đương, mã Writer và PDF khớp `03c2eb6`.
- Ghi kết quả công khai trong `docs/evaluations/family-short-film-dev-baseline-v1.md`. Mỗi ca dùng SQLite mới, bản duyệt và byte PDF lưu cạnh file capture. Hai ca kiểm cuối chạy với Dataset local trong thư mục quyền truy cập riêng.
- Dự toán dưới 190 dòng thay đổi trong plan, thân PR và báo cáo. RED/GREEN N/A vì chỉ thêm hồ sơ đánh giá và tài liệu. Kiểm checksum, nguồn snapshot, nội dung PDF, frontend và CI.
