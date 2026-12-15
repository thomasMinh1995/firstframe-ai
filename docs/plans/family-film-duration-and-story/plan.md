# Phase 1 · Hiệu chỉnh #405 sau #353 và #356

- Dev `25be50851d7a2b74676952184f76082a6c2c4948` ngày 15/12/2026. [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) lưu sáu lượt staging và phạm vi BK-07. Dùng bản lưu của đợt này, độc lập với việc merge báo cáo.
- Bước 03 trước 04, một [PR](pr-2-body.md) `feat/score-family-films-with-rubric-v1-1` → dev, dự toán 475 dòng. Kiểm từng nguồn trước khi lập phiếu. Giữ A/B riêng, khóa định danh và chấm lại từng mốc thay đổi. Giữ v1, mọi điểm cắt và điều cấm. Kiểm thời lượng từng cảnh, lựa chọn và hệ quả.
- Từ backend chạy `python -m pytest -q tests/test_metric_v1_1.py`, dự kiến đỏ do chưa có bộ chấm. Khi xanh, thử thiếu/sai nguồn, thứ tự, mốc, cảnh im lặng và khoảng giao. Tái lập từng bản gốc. Kiểm backend, frontend, mobile, diff dưới 500 dòng và CI đúng SHA.
- Kết quả cục bộ ở [phiếu v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) và [mô tả PR](pr-2-body.md). 19 ca đỏ trên dev vì thiếu metric_v1_1 rồi 19 ca xanh. Đã khóa bảng nguồn và sáu phiếu riêng, so 290 dòng. Chỉ đổi nhãn thao tác khâu. Không triển khai ứng dụng hay thay đổi billing.
