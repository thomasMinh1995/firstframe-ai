# QA-01 — Kịch bản, thoại Việt và hình minh họa

Đo ngày 29/11/2026 trên dev `a3cde174c7037350eaeefae58d14aa42f8a4a63e`
sau [PR #147](https://github.com/thomasMinh1995/firstframe-ai/pull/147),
đối chiếu writer ở BK-02 `4747034e3aabb0082c5fe2a70b7320be5d135655`.
[Plan PR 15](../../plans/qa01-independent-screenplay-quality.md).

**Kết luận trong phạm vi hai ca.** Writer trả được cả bốn cảnh. Ở ca
H02 trên dev, lượt thoại dẫn đến hành động bị viết thành mô tả thay vì
khối thoại, nên yêu cầu này **Chưa đạt**. Sửa một khối thoại H02 đúng
phạm vi. Chất lượng nghệ thuật, độ tự nhiên khi đọc vai và mức hữu ích
của ảnh thật vẫn **Chưa đủ bằng chứng**. Chưa có phiếu của người đọc
độc lập và chưa thu được PNG thật. Đường đọc/xuất PDF qua fixture đạt.

## Hai ca và cách khóa

- **H01 · Đèn máy in.** [BK01-H01](../bk-01-writing-cases/holdout.md) đã
  công bố từ PR #115. Đối chiếu Git dev và thư mục `artifacts/bk*` của
  BK-02–BK-07, tìm tên, mã và cụm nhận diện “đèn báo sáng lại”, “mép giấy
  dừng ở khe”. Git khớp ở tài liệu nguồn BK-01. Hồ sơ phát triển có thể
  truy vết dùng D01/D02, bộ sửa thoại và probe riêng. Giữ H01 cho đánh
  giá nội bộ trong phạm vi hồ sơ đó.
- **H02 · [Cái chậu ở cửa](h02-cai-chau-o-cua.md).** Ca hư cấu mới về
  hai anh em đổi vị trí một vật chắn lối sau lời nhờ. Tìm tên và cụm
  “Luân dắt xe đạp”, “Tín kéo chậu sát mép gạch” trong Git dev và hồ sơ
  BK trước batch. Không có khớp. Cố định quan hệ, xưng hô, thứ tự lời nhờ
  → dời chậu và bánh trước chưa qua thềm.
- Brief, cảnh đầu tự viết, dàn cảnh, yêu cầu cảnh hai, snapshot ảnh và
  tiêu chí phải thấy/phải tránh đều được khóa trước lần gọi đầu tiên.
  Manifest đầu vào qua kiểm checksum lúc bắt đầu batch. Các cặp request
  writer giữ nguyên story plan, cảnh đích, cảnh đầu, dữ kiện tác giả,
  ngôn ngữ và yêu cầu giữa hai SHA. Một đầu ra mỗi phiên bản.
- Phiếu `phieu-doc.md` dùng mã ẩn nguồn và đảo thứ tự giữa hai ca.
  Giá trị đối chiếu giữ trong `reader-key.json` để mở sau khi người
  đọc khóa phiếu. Các quan sát dưới đây là đối chiếu nguồn do người
  chạy ghi. Pilot người dùng giữ trạng thái bỏ qua.

## Bằng chứng chữ

| Ca | Quan sát khi đối chiếu đầu ra |
| --- | --- |
| H01 · kịch bản | Cả hai cảnh không có khối thoại. Một bản giữ “Người phụ nữ giữ nguyên tay trên tiền” nhưng đèn vẫn “chớp chớp”. Bản dev chốt “Đèn báo chớp sáng lại” nhưng cảnh hai thiếu nhịp cho thấy tay vẫn trên tiền. Chưa đủ căn cứ xác nhận cả hai chi tiết ở điểm cắt trong cùng một bản. Độ tự nhiên thoại **Không áp dụng**. |
| H02 · kịch bản và thoại | Bản dev giữ động tác Tín dời chậu và bánh xe chưa qua vạch. “Luân em xin anh Tín nhích chậu một chút” nằm trong khối hành động, 0 khối thoại. Bản nền có câu “Em có thể nhích chậu một chút không anh?”, với chủ thể dời chậu trong câu còn mơ hồ so với ý muốn nhờ Tín. Độ tự nhiên và nhịp nói cần đọc vai. |
| H02 · sửa một câu | “Anh dịch cái chậu sang một chút để em có thể dắt chiếc xe đạp này qua cửa được không?” thành “Anh dịch chậu một chút được không? Em cần qua cửa.” API giữ người nói Luân, tiêu đề, các khối còn lại và bản đã lưu. Đây là đề xuất sửa phạm vi hẹp. |

Lượt writer chạy đường viết đầy đủ trên cả hai SHA. Hai request trên
dev có yêu cầu cảnh riêng và không đi qua nhánh ghép các nhịp hành động.
Kết quả dùng để chọn ca sửa, chưa đánh giá chất lượng của nhánh ghép.
Ưu tiên một ca hồi quy riêng cho yêu cầu thoại bắt buộc bị chuyển thành
hành động. Nếu dùng H02 để sửa, chuyển H02 sang tập phát triển và thay
ca giữ lại trước phép đánh giá tiếp.

## Ảnh, bản đọc và PDF

- **H02** đã gửi 1 lượt ảnh qua API stream. Worker MFLUX timeout sau
  180,06 giây trong lượt này. Mẫu stack ghi Python chờ đọc cấu hình
  startup. `pyvenv.cfg` và nhiều tệp runtime đang ở trạng thái macOS
  `dataless`. Snapshot model đã pin còn thiếu các shard transformer
  local. Không có PNG để chấm.
- **H01** chưa gửi call ảnh. Một số file nguồn QA cũng chuyển sang
  `dataless`. Khôi phục bằng đề xuất writer và nội dung đã khóa. ID
  action mới dạng UUID v5 bị schema từ chối trước stream. Bản khôi
  phục dùng UUID v4 đã qua schema, cùng chữ/scene ID. Dừng trước model
  vì cùng runtime/cache chưa khả dụng. H02 lấy nguyên chữ đã lưu từ
  sự kiện API sửa thoại.
- **Hồi quy với fixture #147 đạt.** Giữ/bỏ, bản đọc và PDF dùng đúng
  ID; vẫn có chữ và ghi chú tại cảnh thiếu ảnh hoặc ảnh đã bỏ. Fixture
  kiểm được hành vi sản phẩm. Kết luận ảnh thật có minh họa đúng người,
  vật và khoảnh khắc vẫn ở trạng thái **Chưa đủ bằng chứng**.

## Cấu hình và bằng chứng

- Ollama local `qwen2.5:7b`, digest
  `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`
  trùng trước và sau lượt chữ. Nhiệt độ 0,3, context 16.384, timeout
  180 giây. 5/5 call chữ, tổng 62,73 giây trong provider. Đã gửi
  1/2 call ảnh, không retry. Phí API 0, trong trần 25 phút.
- Hai checkout sạch, SQLite/dataset/ảnh tạm, auth local cho fixture
  thử, `PYTHON_DOTENV_DISABLED=1`. Không dùng `.env`. MFLUX trỏ
  root tạm, chỉ liên kết runtime và model cache có sẵn.
- Full backend **960 đạt, 1 skip**. Frontend typecheck, lint, 30 bộ test,
  build và diff check đạt. Chromium đạt `feedback-target-reading`,
  `screenplay-context`, `dialogue-revision` và `screenplay-image-panel`.
  RED/GREEN N/A cho PR tài liệu.
- Gói workspace `artifacts/qa01-independent-quality-2026-11-29/qa01-evidence.tar.gz`
  giữ input, text log, raw request/response, kết quả lỗi ảnh, phiếu và
  script. `storage-recovery.json` ghi các file gốc còn `dataless` khi
  tạo gói. SHA-256 gói là
  `39fe9a2ff48a5bb15e1086fff4314b5bad2eeddf0892e30d1c593211c6fae071`.
  Giải nén rồi chạy `shasum -a 256 -c evidence-sha256.txt`.
- Cách tái lập ở checkout đúng SHA, với Python của repo và cấu hình local
  đã khóa. Thư mục mới dùng `cases.json`, `holdout-audit.md` và
  `run-qa.py` cùng helper BK-02 ở thư mục artifacts bên cạnh. Chạy
  `PYTHON_DOTENV_DISABLED=1 python /đường-dẫn/run-qa.py freeze` trên dev,
  tạo `input-sha256.txt` từ cases, frozen, audit, protocol và script.
  Chạy `baseline <deadline-unix>` ở checkout BK-02, rồi
  `current <deadline-unix>` và `image <deadline-unix>` ở checkout dev
  với cùng deadline. Sau khi runtime và cache đủ file local, phần ảnh có
  thể chạy theo snapshot đã khóa mà không cần gọi lại writer.
