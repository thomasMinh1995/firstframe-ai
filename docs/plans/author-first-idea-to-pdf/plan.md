# P0 · PR 12 · Nghiệm thu từ ý tưởng đến PDF

Refs #1024

- Nhánh `feat/author-first-release` vào `dev`, nền `d22f10d38b080e37fb25d703b256d835da7a6072`. Dự toán 420 dòng. PR chỉ bổ sung kiểm thử và hướng dẫn, giữ nguyên các nhánh 01–11 gồm cả 05a, 07a và 07b.
- Phụ thuộc sản phẩm gồm #954, #958, #963, #966, #973, #976, #990, #997, #1001, #1005, #1008, #1011, #1016, #1021 và các sửa tích hợp. Ma trận UI dùng bản tổ hợp riêng có đủ phụ thuộc. Smoke API chạy được độc lập trên dev qua job pytest hiện có. Chưa được phát hành dựa vào riêng CI của PR này.
- Thứ tự kiểm gồm M01–10 viết tay, A01–10 gọi trợ lý theo yêu cầu và X01–04 kiểm nguồn. Xem [ma trận và kết quả](acceptance.md). Chỉ tính đạt khi đủ bằng chứng của cả nhóm. Không cộng gộp chất lượng AI thật hoặc trải nghiệm người mới vào kết quả kỹ thuật.
- Không đổi runtime. Trên dev gốc, UI chưa có nút tự viết khung. Kiểm thử API phải xanh ngay trên hợp đồng hiện có. Khi thao tác khôi phục, tìm snapshot A bằng nội dung đã chọn thay vì mặc định mục cuối luôn là A.

## Chạy lại

1. Dùng checkout sạch không có `.env`, Python 3.13 với requirements-dev, Node và npm ci theo lockfile. Trong backend chạy `PYTHON_DOTENV_DISABLED=1 AI_PROVIDER=disabled python -m pytest -q tests/test_author_first_release.py` và toàn bộ pytest. Trong frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
2. Đặt hai tệp UI của PR này vào cây có đủ 14 PR và sửa tích hợp. Tại frontend build với `NEXT_PUBLIC_AUTH_MODE=local NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8034`, tắt Import. Chạy `node node_modules/next/dist/bin/next start -H 127.0.0.1 -p 3034`. Dùng Chrome và Playwright như job browser. Đặt NODE_PATH tới Playwright và PYTHON tới Python đã có pypdf.
3. Từ backend chạy `python tests/ui_author_first_fixture.py disabled`. Từ frontend chạy `node tests/author-first.browser.cjs disabled`. Dừng API. Lặp với `ollama` ở cả hai lệnh trên thư viện rỗng mới. Fixture chặn ở provider, cả hình và chữ, chặn kết nối ra ngoài và đếm cả lỗi bị bắt. Dùng `ui_workspace_fixture.py` riêng cho bài cần phản hồi giả lập.
4. Đối chiếu route ghi đã bỏ ID, nội dung và metadata PDF theo từng lần tải. Dừng khi phát hiện mất chữ, gọi ngoài ý muốn, sai đích, sai bản hoặc lộ dữ liệu. Không dùng DB thật. Tắt tiến trình thử, giữ bằng chứng đã lọc, chạy lại trên dữ liệu tạm mới. Nếu cần quay lui, gỡ thay đổi test và tài liệu, không ghi đè DB.

## Đối chiếu trên bản tích hợp

Chép thêm test_author_first_release.py vào backend/tests của bản thử. Trong backend với môi trường cách ly ở trên, chạy hai nhóm riêng, không đếm lại khi chạy toàn bộ.

```sh
python -m pytest -q tests/test_author_first.py tests/test_manual_writing_warnings.py tests/test_append_screenplay.py tests/test_screenplay_revisions.py tests/test_screenplay_selection.py tests/test_screenplay_pdf.py tests/test_screenplay_review.py tests/test_scene_suggestions.py tests/test_scene_staging.py tests/test_screenplays.py tests/test_projects.py tests/test_scene_outline.py tests/test_duration_handoff.py tests/test_critic_quoted_sources.py tests/test_gemini_feedback_references.py tests/test_critic_multiple_sources.py tests/test_critic_address_source.py tests/test_stream_recovery.py tests/test_screenplay_import_api.py tests/test_screenplay_import_project.py
python -m pytest -q tests/test_author_first_release.py tests/test_draft_runs.py tests/test_draft_503_continue.py tests/test_draft_release_matrix.py tests/test_draft_recovery_pdf.py tests/test_draft_unavailable.py tests/test_screenplay_import_contract.py tests/test_screenplay_import_validation.py tests/test_pdf_import_corpus.py
```

Chạy bộ mobile với `FIRSTFRAME_QA_APPEND=1` và tour trên Chrome. Với bài sửa thoại ở 320 và 390 px, mở menu sau khi đã tải dự án, chọn **Xem trong mạch cảnh** để kiểm lời thoại trong bố cục mobile. Tách dữ liệu giữa các bài thử lỗi và thử thành công. Các ca ngoài smoke cần cấu hình của từng fixture tương ứng. Xem [kết quả từng nhóm](acceptance.md).

Nếu chưa có đủ phụ thuộc, smoke UI sẽ dừng ở nút tự viết khung. Khi các tính năng có mặt, kỳ vọng cả 12 lượt tắt AI và 9 lượt cấu hình provider đều đạt. Kiểm thử API chạy độc lập với phần giao diện này.
