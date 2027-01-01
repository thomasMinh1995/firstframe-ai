# PR 4 · Bằng chứng xưng hô trong Story Plan

Refs #969

Nhánh `fix/story-address-evidence` vào `dev`, nền `31b5cb0ec16e1ffe01a7a1ecbe96b4a2a41ced75`.
Một PR độc lập, dự toán 180 dòng gồm kiểm tra khi công bố, test và tài liệu.
Không sửa dàn cảnh, cấu hình, số lượt gọi hay dữ liệu tác giả.

1. Trong backend chạy `python -m pytest -q tests/test_critic_address_grounding.py`.
   Trước sửa, góp ý suy từ thiếu lời xưng hô vẫn lọt qua khi bỏ ngoặc.
2. Chặn kết luận thiếu bằng chứng. Chạy lại cùng lệnh, giữ chặn sai nguồn và
   giữ trường hợp tác giả bắt buộc nói hoặc có lời xưng hô thật sự trái yêu cầu.
3. Chạy suite Critic và review, kiểm frontend theo workflow. Dùng fixture offline,
   không gọi Gemini. Chờ đánh giá độc lập trước khi đóng issue.

## Bàn giao sang #356

[#971](https://github.com/thomasMinh1995/firstframe-ai/pull/971) đã vào dev tại `0980d0ec`. Dùng [phiếu Critic](../verify-story-to-pdf-p0/next-p0.md#g0-critic-971-972) để kiểm im lặng, nhầm người nói, cách gọi trái quy ước và ngoại lệ bắt buộc nói trên cùng phiên bản nguồn. Giữ [#969](https://github.com/thomasMinh1995/firstframe-ai/issues/969) mở cho đến khi có đánh giá độc lập. Tách số góp ý sai bị chặn khỏi số lượt rà soát hoàn tất.

## Kết quả hồi quy cục bộ

Trên nền ban đầu, 6 ca đỏ vì không phát sinh ReviewEvidenceError, 4 ca đối chứng xanh.
Trong lúc triển khai, thêm 3 ca đỏ về người nói và từ được dùng, rồi 2 ca đỏ
về lý do đánh giá và lời gọi đúng quy ước. Một đối chứng giữ lời thoại có căn cứ.
Sau sửa, 16/16 qua. Phát lại cặp 01 giữ invalid_quote ở cả hai bản gốc,
hai biến thể bỏ ngoặc chuyển từ lọt đề xuất sang invalid_decision.

Bộ kiểm tra dựa trên mẫu diễn đạt và tên người nói tường minh.
Không suy ra mọi đại từ, biệt danh hay vai giao tiếp. Góp ý bị từ chối vẫn là
review chưa hoàn tất. Chưa đánh giá chất lượng sinh mới hoặc xác nhận độc lập.
