# Plan 2 — Chốt metric v1 và mẫu chấm

Issue [#303](https://github.com/thomasMinh1995/firstframe-ai/issues/303). Task tài liệu, nhánh `evaluation/screenplay-quality-and-continuity-rubric`, base `dev` tại `0ae37b8f58b6b313c85deab87a2d04a9d8755414`. [PR #302](https://github.com/thomasMinh1995/firstframe-ai/pull/302) đã squash merge.

## Mục tiêu và phạm vi

Bàn giao [phiếu metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md) dùng được cho phim gia đình đời thường Việt Nam 2–3 phút. Ưu tiên mốc kết của từng cảnh trước phần chấm chất lượng. Dùng [phiếu đọc hiện có](../screenplay-quality-and-feedback.md#phiếu-đọc-nội-dung-và-tiêu-chí-hoàn-tất) và [phim tham chiếu](../../evaluations/vietnamese-short-film-references/README.md) làm nền.

## Thực hiện

1. Viết quy tắc chấm mốc có căn cứ từ brief hoặc lựa chọn được tác giả duyệt. Ghi riêng cảnh, hành vi kết hoặc câu kết, người nói, trạng thái cần giữ và hành động nào thuộc cảnh kế tiếp.
2. Soạn ba bản cảnh từ cùng brief *Chiếc khóa kéo*. Dùng một điểm nối cảnh chung để đọc được xuyên cảnh. So sánh câu thoại trước điểm cắt, phần kéo dài sau điểm cắt và cách kể bằng cử chỉ.
3. Tách mẫu đọc khỏi đáp án để hai người điền phiếu độc lập. So mức chấm và chi tiết họ viện dẫn, ghi cách xử lý bất đồng vào hồ sơ hiệu chỉnh. Khóa cùng phiên bản phiếu cho bản chuẩn và bản nới Writer trước lượt đo thực tế.

## Kiểm và nghiệm thu

- RED/GREEN N/A vì phạm vi là tài liệu. Kiểm đúng nguồn brief, nhãn kỳ vọng của ba mẫu, thứ tự các khối, liên kết và tính đầy đủ của phiếu.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend checkout cách ly. Kiểm diff từ `origin/dev`, mục tiêu dưới 260 dòng và giới hạn 499 dòng. PR dùng [mẫu thân PR](pr-2-body.md).
- Hai người đọc xác nhận được mốc của từng cảnh và nêu dẫn chứng cho mức chất lượng. Bất đồng còn mở được ghi cùng lý do và quyết định hiệu chỉnh trước khi dùng metric v1 để chạy baseline.
