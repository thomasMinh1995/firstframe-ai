# Plan 1 — Xác minh phim và chú giải đoạn tham chiếu

Issue [#301](https://github.com/thomasMinh1995/firstframe-ai/issues/301). Task tài liệu, nhánh `docs/vietnamese-short-film-references`, base `dev` tại `03c2eb6dfb34cc69e05790aeeda53f2967436a40`.

## Mục tiêu và phạm vi

Bàn giao danh mục 21 tựa theo thứ tự VOH và chú giải các đoạn đã kiểm ở *Tin Nhắn Của Cha*, *Ươm nắng* và *Điều con chưa nói*. Các ví dụ này là đầu vào cho issue chốt metric v1.

- Mỗi tựa có bản hoặc nơi đăng, thời lượng xác minh được, link và mức tiếp cận.
- Mỗi đoạn dùng để xây tiêu chí có mốc thời gian, chi tiết quan sát được và điều khán giả có thể suy ra.
- Các nguồn chỉ có hồ sơ, trích đoạn, hoặc bị giới hạn truy cập giữ trạng thái tương ứng. Ghi rõ mức căn cứ của nhận xét.

## Tiến hành

1. So danh mục với [21 tựa VOH](https://voh.com.vn/phim/phim-ngan-viet-nam-373986.html). Dùng tên và ê-kíp hoặc mô tả để kiểm các kết quả trùng tên.
2. Kiểm các đoạn liên quan trong ba bản phim đã xác minh. Đánh dấu rõ mốc từ trình phát và mốc chỉ đối chiếu qua khung xem trước hoặc mô tả nguồn.
3. Rà danh mục và chú giải để bàn giao cho issue metric v1. Kết quả nằm trong [danh mục và phiếu đọc](../../evaluations/vietnamese-short-film-references/README.md).

## Kiểm và nghiệm thu

- RED/GREEN áp dụng cho thay đổi hành vi. Issue này cập nhật tài liệu nên ghi N/A, kiểm số tựa, mốc có nằm trong thời lượng bản xem, trạng thái truy cập và liên kết Markdown.
- Chạy chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend của checkout cách ly. Kiểm diff và số dòng với `origin/dev`.
- PR dùng [mẫu thân PR](pr-1-body.md), mục tiêu dưới 160 dòng thêm + xóa và giới hạn 499 dòng. Đối chiếu CI trên SHA của PR trước khi chuyển tiếp.
