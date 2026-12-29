Closes #874

## [Import 13/13] Nghiệm thu nhập kịch bản, kiểm giới hạn và cờ tắt

- feat/import-acceptance → dev, nền ce8a525cbd5fc22804a3810caafd565e41f4165b. Dự toán 310–465 dòng.
- Đỏ → xanh trên checkout cách ly · `node tests/import-review.cjs <out> và node tests/import-acceptance.cjs <out>`. Chốt nhầm thoại cùng dòng → chặn trước khi gửi và đo 24 mẫu
- Kiểm frontend · `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- [Kết quả A1–A9 và hướng dẫn chạy lại](docs/plans/import-screenplay/acceptance.md). Dùng Python 3.13 với requirements-dev và SQLite tạm. Chạy `python -m pytest -q -n 2 --dist worksteal`, `python -m scripts.check_import_samples` với mẫu tổng hợp, Playwright import, history và `pnpm run test:browser:screenplay-mobile`.
- Số dòng, kết quả và phạm vi nghiệm thu · ___
- Không gọi AI hoặc bật tính năng trên môi trường dùng chung.
