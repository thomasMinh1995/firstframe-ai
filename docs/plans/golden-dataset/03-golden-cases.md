# Plan 3 — Tạo sáu ca golden v1

Issue [#310](https://github.com/thomasMinh1995/firstframe-ai/issues/310). Task dữ liệu đánh giá, nhánh `evaluation/family-short-film-golden-dataset`, base `dev` tại `6a142b23717a6690cf1989de8a2989ab1cc2ba79`. [PR #304](https://github.com/thomasMinh1995/firstframe-ai/pull/304) đã squash merge.

## Mục tiêu và phạm vi

Bàn giao sáu brief phim gia đình Việt Nam 2–3 phút để dùng [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md). Hai ca hồi quy và hai ca phát triển có trong [bộ dữ liệu](../../../demo/evaluations/family-short-film-golden-v1/README.md). Hai ca kiểm cuối do QA giữ ở tệp riêng ngoài Git.

## Thực hiện

1. Lấy nguyên văn brief *Chiếc khóa kéo* và *Chiếc cúc áo* từ gói bằng chứng đã lưu. Ghi nguồn, dàn cảnh đã duyệt và kết quả mốc 12/12 và 11/11 của lượt trước.
2. Soạn hai ca phát triển khác nhau về cách kể. Một ca đặt trọng tâm ở cử chỉ và khoảng lặng. Một ca cần lời thoại để hai nhân vật phối hợp. Soạn thêm hai tình huống hộ gia đình khác và lưu riêng theo quy trình kiểm cuối.
3. Ghi mục đích, mốc vào, các hành động theo thứ tự, điểm dừng và trạng thái tại điểm cắt cho từng cảnh. Ghi phần được mở, mẫu đạt, mẫu trượt và công đoạn để xác minh. Khóa phiên bản và checksum của tệp đầu vào.
4. Tự đọc lại cả sáu ca bằng metric v1. Ghi mức kiểm chứng và chỗ bổ sung phiếu đọc độc lập khi có người đọc. Dùng manifest để kiểm danh tính hai ca kiểm cuối khi nạp vào lượt QA được chỉ định.

## Kiểm và nghiệm thu

- RED/GREEN N/A vì phạm vi là dữ liệu và tài liệu. Kiểm đúng số ca từng nhóm, brief gốc, mốc cắt, trạng thái, điểm khóa thoại, đường dẫn và checksum. Rà diff để xác nhận chỉ bốn brief xuất hiện trong Git.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend checkout cách ly. PR dùng [mẫu thân PR](pr-3-body.md), dự kiến dưới 420 dòng và giới hạn 499 dòng.
- Hai lượt kiểm cuối chạy bằng đường dẫn tệp QA chỉ định và cùng metric v1. Giữ các ca ngoài dữ liệu chỉnh Writer. Nếu một ca được dùng để chỉnh, ghi nhận việc chuyển nhóm và chọn ca kiểm cuối mới.
