# QA-02 — MFLUX đúng pin và một ảnh M3

Nền `dev` tại `5b086a4bd65c577b491f1931eaee19bf99dc2cbb`,
nhánh `fix/mflux-pinned-smoke`. Lượt này tiếp nối
[diễn tập QA-02 kỹ thuật](qa02-technical-rehearsal-2026-11-29.md),
khi `pyvenv.cfg`, tokenizer và các shard trong cache cũ còn
`dataless`. Dữ liệu và ảnh thử ở checkout QA tạm ngoài vùng đồng bộ.

## Khôi phục runtime và cache

- Host Darwin arm64. Tạo venv Python 3.12.13 tại
  `backend/.data/image-runtime` và cài đúng
  [lockfile runtime ảnh](../../backend/requirements-image.txt).
  `pip check` qua. MFLUX 0.23.0, MLX và MLX Metal 0.32.4, Hub 1.33.0.
  Import CLI và thử truy cập Metal bằng đúng interpreter của venv.
  Sandbox shell không cấp thiết bị Metal. Lượt kiểm runtime dùng
  phiên đã cấp quyền và thấy `Device(gpu, 0)`.
- Khôi phục vào cache QA riêng. Tải các file còn thiếu và dùng lại
  `text_encoder/0.safetensors` sau khi bản local khớp SHA-256 với
  manifest ở đúng revision. Lệnh chạy từ `backend/`.

  ```sh
  HF_HOME="$PWD/.data/image-models" HF_HUB_OFFLINE=0 \
    .data/image-runtime/bin/hf download filipstrand/Z-Image-Turbo-mflux-4bit \
    --revision b3a8f31115a11f2f9e2fa0bfbc8d78dcc3e6568b \
    --cache-dir .data/image-models/hub
  ```

  [Revision đã pin](https://huggingface.co/filipstrand/Z-Image-Turbo-mflux-4bit/commit/b3a8f31115a11f2f9e2fa0bfbc8d78dcc3e6568b)

- **File local đạt.** Đọc và đối chiếu hash của cả 21 file
  (5.911.138.787 byte), gồm 5 tệp weights và 3 index. Mọi shard
  trong index đều có mặt. Tất cả symlink trỏ vào blob local trong
  cache QA và không còn file dở hoặc `dataless`.
- **Parser đạt** trong 2,08 giây trên cùng đường dẫn snapshot, với
  `weights_loaded: false`, Z-Image-Turbo, 768×432, 9 bước,
  một seed 42 và lượng tử hóa 4 bit.

## Một lượt M3 thật qua API

**Đạt.** Dùng một cảnh hư cấu đã lưu ở revision 7. An úp điện thoại
trên bàn gỗ, ánh sáng từ cửa sổ rọi qua cạnh bàn. GET trước khi chạy
xác nhận lịch sử ảnh M3 rỗng.

1. Gửi đúng một POST `/api/projects/{id}/screenplay-sketches/stream`,
   request ID `b389f53e-7eb3-4ffa-9bf1-76b23fa0ee1e`. Client
   chờ tối đa 210 giây. Provider có giới hạn 180 giây.
2. Stream HTTP 200 có một chuỗi checkpoint, sinh ảnh, kiểm PNG và
   lưu. Sự kiện cuối `result` có đúng một mục `ready`, hoàn tất sau
   160,769 giây theo thời gian backend ghi. Snapshot khớp toàn bộ
   kịch bản đã lưu, đúng revision 7 và ID cảnh đích. Chữ không đổi.
3. Gửi `keep` với revision 9. GET sau đó xác nhận revision 10,
   lựa chọn trỏ đúng ID lượt thử và vẫn chỉ có một lượt ảnh M3.
   GET ảnh trả PNG tĩnh 768×432, giải mã được, 440.185 byte.
   SHA-256 `8cc6155cd6458f0eb4df4c351f51dd24df772f44506d012905f18cb12d70d669`.

Lượt này kiểm sinh, giữ và đọc lại ảnh từ kịch bản đã lưu. PNG,
log và request/response tổng hợp được giữ ngoài diff.

## Kiểm thử

- API dùng backend Python 3.13 với `PYTHON_DOTENV_DISABLED=1`,
  `AUTH_MODE=local`, `SCENE_IMAGE_PROVIDER=mflux` trên loopback.
  Checkout không có file `.env` tự nạp. SQLite và PNG riêng ở
  `backend/.data` của checkout thử, adapter sinh ảnh offline.
- Frontend đã qua typecheck, lint, 30 bộ test, build và diff check.
  Backend 960 test đạt, 1 skip. RED/GREEN không áp dụng cho PR báo cáo.
