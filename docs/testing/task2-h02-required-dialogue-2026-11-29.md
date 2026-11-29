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
