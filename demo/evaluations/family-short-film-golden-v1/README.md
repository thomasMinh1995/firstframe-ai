# Golden dataset v1 — Phim ngắn gia đình

[Manifest](manifest.json) chốt sáu ca theo [metric v1](../../../docs/evaluations/screenplay-quality-rubric-v1/README.md). Các brief hướng tới phim đời thường Việt Nam dài 2–3 phút, về cha mẹ và con đã lớn. Mỗi cảnh ghi mục đích, mốc mở, thứ tự hành động và điểm dừng kèm trạng thái phải giữ.

| Nhóm | Số ca | Phạm vi |
| --- | ---: | --- |
| Hồi quy | 2 | *Chiếc khóa kéo* và *Chiếc cúc áo*. Giữ nguyên tiêu đề, ý tưởng và ràng buộc của brief trong gói bằng chứng. |
| Phát triển | 2 | *Bát canh để phần* thử cách kể bằng khoảng lặng. *Chậu húng qua ngưỡng cửa* thử lời thoại giúp hai người phối hợp. |
| Kiểm cuối | 2 | Hai brief gốc do QA giữ trong `holdout.json` ngoài Git. Manifest ghi mã ca và SHA-256 của tệp. |

## Lượt phát triển

Mở [cases.json](cases.json) để lấy đúng bốn ca hồi quy và phát triển. `idea`, `constraints` và `language` là dữ liệu brief cho lượt chạy. Các trường `scenes`, `flexible` và `examples` phục vụ người chấm. Cảnh được đánh số theo thứ tự. `stop.event` là mốc phải đạt. Khi `stop.kind` là `dialogue`, sự kiện là câu nguyên văn của `stop.actor`. `stop.state` cho biết điều phải đúng tại điểm cắt.

Đối chiếu khung truyện ở Story Plan, các mốc và trạng thái ở dàn cảnh, khối hành động hay thoại ở Writer và bản xuất ở PDF. Manifest ghi loại bằng chứng cho mỗi công đoạn. Dùng `flexible` và ví dụ đạt/trượt để chấp nhận cách xử lý khác khi các mốc chung vẫn đúng.

Hai ca hồi quy ghi tên tệp brief, dàn cảnh đã duyệt, bản Writer và số liệu trong gói bằng chứng QA. Kết quả **12/12** và **11/11** dẫn về lượt trước, dùng làm mốc đối chiếu khi chạy lại. Mức kiểm chứng của v1 là đã rà trường dữ liệu và kỳ vọng theo brief. Thời lượng từng bản cần đo trong lượt chạy từ brief đến PDF.

## Lượt kiểm cuối

Người chấm nạp tệp QA bằng đường dẫn chỉ định và so SHA-256 trên toàn bộ byte với manifest. Kiểm đúng hai mã ca, rồi chỉ đưa dữ liệu brief vào lượt chạy. Kỳ vọng và kết quả kiểm cuối do QA giữ riêng khỏi lượt tinh chỉnh cho tới khi chốt bản Writer cần đối chiếu.

Khi bản chuẩn cần chạy hai ca này sớm hơn, giữ đầu vào và điểm của cả hai bên trong hồ sơ QA. Sau khi chốt bản nới, so với bản chuẩn của chính ca đó bằng cùng metric v1. Khi một ca đã được dùng để tinh chỉnh, chuyển nó sang nhóm phát triển và khóa một brief kiểm cuối mới cho lượt sau.

## Phiên bản và kiểm chứng

- `working_set.sha256` và `holdout.sha256` tính trên đúng byte UTF-8 của từng tệp. Lượt chấm ghi mã dataset, phiên bản brief, phiên bản metric và checksum đầu vào đã dùng.
- Kiểm sáu mã ca duy nhất, cách chia 2 + 2 + 2, các brief hồi quy so với gói nguồn, mốc từng cảnh và kiểm cuối nằm ngoài Git.
- Hai phiếu đọc độc lập có thể bổ sung chứng cứ về cách áp dụng phiếu. Nếu tiêu chí thay đổi, ghi phiên bản và dùng cùng phiên bản cho cả hai bản đem so.
