Refs #894

## P17 · Nghiệm thu kỹ thuật PDF local

- feat/pdf-import-acceptance → dev, nền a9429c9338c806f1583385b74866c6cfa09a44ee. Dự toán 180–350 dòng.
- Đối chiếu mẫu cố định, khôi phục khi tắt cờ, backup và ghi giới hạn trước khi cân nhắc mở thử. Không phê duyệt phát hành.
- pytest -q tests/test_pdf_rollback.py và Chrome với fixture tạm.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`
- SHA, số dòng và kết quả · ___
