# SEC-09 · Quyền tệp SQLite

- Issue [#277](https://github.com/thomasMinh1995/firstframe-ai/issues/277).
- Nhánh `fix/sqlite-storage-permissions`, base `dev`, SHA `92e87d6bb1bf4cbd808839166747807a727ebc96`.
- Dự toán 150–260 dòng thêm và xóa. Độc lập với PR worker của dataset.

## Nghiệm thu

- Trên POSIX, kết nối project, bản ghi và review dùng cùng quy tắc quyền. Thư mục mới do ứng dụng tạo dùng quyền owner. Tệp mới có tối đa `0600`. Khi mở dữ liệu cũ, SQLite và các tệp WAL, SHM, journal được bỏ quyền group và other.
- Khi tạo file ban đầu, đóng descriptor dành cho khởi tạo trước khi bất kỳ kết nối nào trong tiến trình mở nó. Thao tác quyền trên tệp cũ giữ cơ chế khóa của SQLite. [Tài liệu SQLite về khóa POSIX](https://www.sqlite.org/howtocorrupt.html#_posix_advisory_locks_canceled_by_a_separate_thread_doing_close_)
- Dữ liệu và phục hồi vẫn đọc được qua các luồng dự án và bundle.

## Kiểm chứng

- RED trên baseline bằng `tests/test_sqlite_permissions.py` và ca round trip trong `tests/test_dataset_bundle.py`. Kiểm tệp mới, tệp cũ và WAL/SHM trên SQLite tạm.
- Sau sửa chạy lại các ca này, bộ dataset/draft/phục hồi, toàn bộ backend và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend. Tắt dotenv và dùng thư mục tạm.
- Tự review diff trên GitHub và chờ bốn check trên đúng head.

Trên baseline, các tệp SQLite mới, WAL/SHM cũ và review nhập từ bundle có mode `0644`. Sau sửa, các ca đều xanh với mode `0600` trong fixture. Bộ liên quan có 97 ca đạt, backend có 964 ca đạt và 1 skipped, frontend có 31 suite đạt.
