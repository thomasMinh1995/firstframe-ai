# Task 2 (#96) — Lượt A/B đầu cho thoại bắt buộc H02

**Chưa đạt tiêu chí merge.** A là `dev` tại `8577c5a`. B là
ứng viên `7bc3e00` trên `fix/required-screenplay-dialogue`,
prompt `screenplay-scene-v29-required-dialogue`.

## Đối chứng

Kiểm checksum gói QA-01 và hai snapshot. Cả hai bản dựng cùng
request từ H02 đã khóa và chạy qua `/screenplay-proposals/stream`
với SQLite/dataset tạm. Khớp từng byte ở `input_text` và cùng
schema `SceneWritingResult`. Bản A khớp prompt QA-01 đã ghi.
Hai bản dùng Ollama local `qwen2.5:7b`, digest
`845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`,
nhiệt độ 0,3, context 16.384, timeout 180 giây. Cả hai stream
kết thúc `result`, lưu đề xuất `ready` và giữ nguyên bản tác giả.

| Lượt | Kết quả nội dung |
| --- | --- |
| H02 A, 15,85 giây | **Trượt.** Hai khối `action`, 0 khối `dialogue`. Câu “Anh ơi, em muốn dắt xe qua, có thể nhích chậu một chút không?” bị đặt trong khối hành động. |
| H02 B, 8,82 giây | **Trượt.** Khối `dialogue` của Luân đã đứng trước khối Tín nhích chậu. Câu “Anh nhích chậu tí được không, em?” dùng “em” để gọi anh trai. Khối cuối dừng ở chậu dưới giọt nước và thiếu bánh trước xe chưa qua vạch. |

Dùng **2/8 call chữ**, 0 call ảnh. Dừng theo plan ở lần đầu B
vi phạm yêu cầu. Chưa gọi model cho H01 và hai cặp H02 còn lại.
H01 đã qua bước phát lại đầu ra QA-01 để kiểm request, tuyến
writer và nguồn SQLite. Kết quả phát lại chỉ xác nhận hợp đồng
kỹ thuật. Issue #96 vẫn mở.

## Kiểm kỹ thuật

- RED thiếu chỉ dẫn đưa lời bắt buộc vào khối thoại. GREEN qua
  93 test tập trung. Rút gọn phần minh họa JSON để ca đã ghi
  vẫn vừa giới hạn ngữ cảnh, giữ nguyên ngưỡng và kỳ vọng cũ.
- Backend 961 test đạt, 1 skip. Frontend typecheck, lint,
  30 bộ test, build và diff check đều qua. Checkout sạch và
  truyền cấu hình trực tiếp, không dùng `.env`.
- Giữ bằng chứng ngoài diff tại
  `artifacts/task2-h02-dialogue-2026-11-29/h02-ab-evidence.tar.gz`.
  SHA-256 `0c1eff8ab05924a5857252f461e8d1ce6c0fa85756632d3f8d1b5c764a401bd3`.

## Vòng hai — Xưng hô và trạng thái điểm cắt

**Chưa đạt tiêu chí merge.** A giữ `8577c5a`, B là `ceadf1b`
với prompt `screenplay-scene-v30-dialogue-cut-point`. Cùng
snapshot và cấu hình Ollama đã khóa, qua route stream với SQLite
tạm, không dùng `.env`. Cả hai đề xuất `ready` và giữ nguyên
bản đã lưu.

Request B chứa đúng hai map. Tín xưng anh, gọi em. Luân xưng em,
gọi anh. Bỏ hai map khỏi request B cho kết quả JSON đầu vào
khớp A. Preflight H01 cũng khớp dữ liệu và schema ở hai nhánh.

| Lượt | Kết quả nội dung |
| --- | --- |
| H02 A, 15,36 giây | Lời nhờ xuất hiện cả trong `action` lẫn `dialogue` và thiếu trạng thái bánh trước ở khối cuối. |
| H02 B, 10,81 giây | Lời Luân nằm trong `dialogue` trước khi Tín kéo chậu. Khối cuối có “bánh trước xe đạp Luân vẫn chưa qua vạch gạch”. Luân vẫn gọi Tín là “em” trong “Anh có thể nhích chậu ra một chút không, em?”. |

Dừng tại H02 B đầu tiên theo plan. Đã dùng **2/6 call mới**,
**4/8 call tổng**, 0 call ảnh. H01 thật và hai lượt xác nhận
H02 B chưa chạy. Bộ trích xuất đã đưa đúng dữ kiện vào request.
Ca thoại thật vẫn trượt vì model dùng sai đại từ.

RED xác nhận thiếu map và hướng dẫn điểm cắt. GREEN 154 test
tập trung. Backend 964 test đạt, 1 skip. Frontend typecheck,
lint, 30 bộ test, build và diff check đều qua. Giữ ngưỡng context
11.776 byte. Bằng chứng vòng hai nằm ngoài diff tại
`artifacts/task2-h02-dialogue-2026-11-29/h02-ab-round2-evidence.tar.gz`.
SHA-256 `1c982a44782b621716af0bdcadef49ed6086c4af63d19dedd58255423cc7c2c9`.

## Vòng ba — Kiểm từ gọi trực tiếp

**Chưa đạt tiêu chí merge.** B là `1a8efdc`, prompt
`screenplay-scene-v31-direct-address`. Đối chứng A H02 từ
vòng đầu và A H01 từ QA-01 khớp request khi phát lại trên
`8577c5a`. Hai snapshot và cấu hình Ollama giữ đúng như trước.
Chỉ gọi model cho B qua route stream với SQLite/dataset tạm
và không dùng `.env`.

- **RED/GREEN.** Câu vòng hai kết thúc bằng “, em?” cho đề
  xuất `ready` trên đầu PR cũ. Sau sửa, API trả 502 và lưu
  đề xuất `failed`, một call, bản đã lưu nguyên vẹn. Hai ca
  Luân xưng “em” hợp lệ và lược đại từ vẫn thành `ready`.
- **H02 B, 14,76 giây — trượt.** Đề xuất `ready` đặt lời
  Luân trước hành động Tín kéo chậu, giữ nước rơi vào chậu
  và ghi bánh trước chưa qua vạch. Luân nói “bánh xe anh”
  rồi hỏi “Em có thể nhích chậu một chút không?”. Câu hỏi
  có chủ ngữ “em”, thành lời xin phép tự nhích chậu. Câu
  này không thể hiện đúng yêu cầu Luân nhờ Tín nhích chậu.
  Phát lại phần kiểm xác nhận mẫu từ gọi trực tiếp hiện có
  không nhận diện mâu thuẫn trong câu này.
- **Dừng sau 1/4 call mới, 5/8 tổng.** Chưa chạy H01 B thật
  hoặc hai lượt B xác nhận H02. Preflight H01 xác nhận
  request và schema khớp nguồn đã khóa. Issue #96 còn mở.

157 test tập trung qua. Backend 967 đạt, 1 skip. Frontend
typecheck, lint, 30 bộ test, build và diff check đều qua.
Bằng chứng ngoài diff ở
`artifacts/task2-h02-dialogue-2026-11-29/h02-ab-round3-evidence.tar.gz`.
SHA-256 `121ce20fbaccb429d6692d776ca298934596d96433abe81d47f17c2cadc7726a`.

## Vòng bốn — Người thực hiện trong lời nhờ (02/12/2026)

**Chưa đạt tiêu chí merge.** Ứng viên B `ddd096a` dùng
`screenplay-scene-v32-request-actor`. So với B vòng ba,
request H02 giữ nguyên JSON và schema, chỉ thêm chỉ dẫn
nhờ đúng người sẽ thực hiện hành động trong một câu prompt.
Đối chứng A của H02 và H01 vẫn khớp khi phát lại trên
`8577c5a`. Lượt thật dùng SQLite/dataset tạm và không dùng
`.env`. Giữ model, digest và tham số đã khóa ở các vòng trước.

- **RED/GREEN.** Test request trượt trên `1471e92` vì thiếu
  chỉ dẫn người thực hiện. Bản sửa qua 157 test tập trung,
  gồm ca giữ ngưỡng context và kiểm từ gọi trực tiếp.
- **H02 B, 41,42 giây — trượt.** Luân nói “Anh em, bánh xe
  anh hơi kẹt. Em có thể nhích chậu một chút không?”. Câu sau
  vẫn là lời xin phép tự nhích chậu. Khối cuối đặt đúng Tín
  kéo chậu, nước tiếp tục rơi vào chậu và bánh trước còn
  trước vạch. Đề xuất `ready` vẫn giữ nguyên bản đã lưu.
- **Dừng sau 1/4 call mới, 6/9 tổng.** H01 qua kiểm hợp đồng
  request bằng phát lại. Lượt H01 thật và hai lượt H02
  xác nhận chưa chạy. Issue #96 vẫn mở.

Backend 967 test đạt, 1 skip. Frontend typecheck, lint, 30 bộ
test, build và diff check đều qua. Bằng chứng ngoài diff ở
`artifacts/task2-h02-dialogue-2026-11-29/h02-ab-round4-evidence.tar.gz`.
SHA-256 `75c6a0b95e1207c9ea67fde8a931e2bcc3d6ff563ded9a182d0644023eac70e3`.
