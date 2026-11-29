# QA-02 kỹ thuật — Diễn tập trên SQLite tạm

Ngày 29/11/2026. Baseline dev `a0efaa47d59f52b7273b7e3f6b65a69908c9cdeb`,
sau [PR #149](https://github.com/thomasMinh1995/firstframe-ai/pull/149).
[Plan PR 16](../plans/qa02-technical-beta-rehearsal.md).

| Phần | Kết quả | Bằng chứng |
| --- | --- | --- |
| Auth middleware và quyền dự án | **Đạt** với verifier giả | A đọc tài nguyên thật trong SQLite thử. B và admin nhận 404 với đúng ID dự án, PNG và PDF kèm ảnh, cũng như route stream. |
| Phiên Google ở frontend | **Đạt** với SDK/API giả | Đăng nhập lại cùng tài khoản, đổi tài khoản, thu hồi Blob URL ảnh cũ và logout. |
| Google staging | **Chưa kiểm** | Đợt diễn tập dùng fixture local. Chưa có lượt staging với Firebase thật và tài khoản thử đã cấp. |
| Quota M3 và replay | **Đạt** | M3 19 → 20, replay giữ đúng một lần gọi trên A, lượt 21 báo lỗi, B vẫn tạo được lượt riêng. |
| Backup/restore SQLite và ảnh | **Đạt** | Integrity và checksum qua. Owner, revision, lịch sử và PNG trong PDF phục hồi đúng bản đã lưu. |
| MFLUX trên máy QA | **Bị chặn ở file local** | Runtime và model cache đúng pin còn tệp `dataless`. Parser chưa chạy, 0 lượt sinh ảnh thật. |

## Auth và quota

Probe tái dùng fixture đăng nhập của `test_authentication.py` cùng một
project A xuyên qua quota, quyền truy cập và restore. A và B chỉ thấy
project mình trong danh sách. Với tài nguyên A đã có thật trong DB thử,
A lấy được PNG 768×432 và PDF đọc được. B/admin nhận 404 khi mở dự án,
đọc PNG, tải PDF hoặc gọi stream bằng payload hợp lệ của A. Revision
và số call ảnh giữ nguyên sau các yêu cầu bị chặn. Suite hiện có kiểm
401, 403, loopback/CORS và phân quyền legacy.

Seed 19 lượt M3 đã bỏ rồi gọi route stream với provider giả. Lượt 20
trả `result` và số call của A là 1. Replay nguyên payload gồm revision
ban đầu trả cùng project. Lượt 21 dùng request ID mới và revision
hiện hành, HTTP 200 với sự kiện cuối `error` báo trần 20. DB giữ 20
lượt và call vẫn là 1. B tạo được một lượt riêng. A vẫn giữ ảnh, chọn
nguồn, viết tay, lưu và tải PDF. Full backend bao gồm trần chọn nguồn,
guard lượt tạo nháp và hồi phục kết quả nhận muộn. Các bằng chứng quota
này áp dụng theo từng dự án.

## Backup và restore

Dùng helper `backup` của `test_sqlite_recovery.py`. Sau khi client thử
đóng và không còn writer hoạt động, sao lưu bằng SQLite backup API
và copy `scene-images/`. Kiểm `PRAGMA integrity_check`. Project A có
chữ Việt, lịch sử, PNG M3 đã giữ, bản chọn với ID ảnh đóng băng và
checkpoint lượt nháp thuộc process cũ.

Sau backup, sửa tiêu đề và làm hỏng PNG trên nguồn thử, rồi chuyển DB
và cây ảnh nguồn sang thư mục ngoại tuyến. Copy bản backup sang thư
mục mới. Trước khi khởi động backend, checksum DB trùng, integrity
báo `ok` và SQL xác nhận owner A, revision 16. Backend phục hồi lấy
đúng snapshot, lịch sử, PNG và PDF. Dùng `pypdf` kiểm pixel của ảnh
nhúng trong PDF trùng PNG của cảnh, cùng checksum PDF trước backup.
B vẫn nhận 404 với cả ba route. A lưu tiếp thành revision 17 và tải
lại đúng bản PDF đã chọn.

Lượt nháp cũ chuyển `interrupted`, giữ candidate, candidate revision
và call đã ghi. Bộ đếm provider không tăng trong restore, restart,
đọc hoặc tải PDF. Hash DB, PNG và PDF ghi trong `rehearsal.log`.

## Blocker MFLUX

Trên host QA Darwin arm64, kiểm đường dẫn thật và cờ file cho revision
`b3a8f31115a11f2f9e2fa0bfbc8d78dcc3e6568b`. `bin/python`, một shard
text encoder và shard VAE đọc được. `pyvenv.cfg`, tokenizer/config,
các index shard, `text_encoder/1.safetensors` và cả hai shard
transformer còn `dataless`. Kết quả khớp nguyên nhân startup bị chặn
ở QA-01. Kiểm preflight kết thúc với 0 call ảnh, parser chưa chạy.
Điều kiện để chạy tiếp là runtime và bộ cache đã pin đầy đủ trên
host QA ngoài thư mục đồng bộ. Sau đó chạy parser 30 giây và một lượt
M3 thật với timeout 180 giây theo plan. Bằng chứng đọc và PDF chữ ở
đợt này đến từ fixture riêng.

## Lệnh và bằng chứng

- Checkout sạch, SQLite/dataset/ảnh tạm, `PYTHON_DOTENV_DISABLED=1`,
  không `.env`. Python 3.13.14, Node 26.0.0, pnpm 11.13.1.
- Backend `python -m pytest -q`: **960 đạt, 1 skip**. Probe tích hợp
  riêng: **1 đạt**. Frontend typecheck, lint, **30 bộ test**, build và
  diff check đạt.
- Chromium đạt `feedback-target-reading`, `screenplay-context`,
  `dialogue-revision`, `screenplay-image-panel` và
  `authentication.browser.cjs` với build Google fixture.
- Gói local `artifacts/qa02-technical-2026-11-29/qa02-evidence.tar.gz`
  gồm probe, lệnh, log, ảnh chụp fixture và checksum. SHA-256 gói:
  `024b208701c97ec1d5f675e6ecfb2e8fc45f45cb10b368e4961e31da707dbaa1`.
  Giải nén, chạy `shasum -a 256 -c evidence-sha256.txt`. Để chạy lại
  probe, copy `qa02_probe.py` vào `backend/tests/` trong checkout QA,
  chạy `PYTHON_DOTENV_DISABLED=1 python -m pytest -q -s backend/tests/qa02_probe.py`
  từ repo root. Fixture tạo dữ liệu mới trong thư mục tạm.
- RED/GREEN N/A cho PR báo cáo. Hai mục mở là Google thật trên staging
  và sinh ảnh thật trên host có runtime/cache đầy đủ.
