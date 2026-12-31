# Từ chuyển biến tác giả đến PDF · P0 01–05

Nền dev 7b2787e63badcda0731e01d3eb52e34f9f89f8ce, main 180612ad. Mục tiêu là dừng đúng bản sai trước Critic, rồi kiểm một lô sáu phim trên cùng SHA. Giữ nguyên quyền chọn của tác giả, không sửa bản nguồn, không mở hai mẫu độc lập #367.

| Thứ tự | Phạm vi và nhánh dự kiến vào dev | Nghiệm thu |
|---|---|---|
| 01 · Refs #297 | fix/verify-authored-story-turns · khoảng 140 dòng | Từ một yêu cầu chuyển biến rõ và hành động được xác nhận, kiểm người làm, phủ định, kết quả. Giữ diễn đạt tương đương và phần tự do. Dừng trước đánh giá và dàn cảnh, giữ bản nguồn. |
| 02 · Refs #297 | Cùng PR với 01 · khoảng 80 dòng | Với một lời chốt duy nhất, thử cùng câu bị đổi khi có và không có ngoặc, dấu câu, Unicode, câu đúng, lời kể. Chỉ phục hồi lời đúng khi đủ bằng chứng. Cả hai bước dùng chung phiên bản checkpoint mới. |
| 03 · Refs #353, #725 | fix/preserve-staging-evidence-and-scene-cuts · PR #852, tối đa 499 dòng | Ghép dev, giữ chẩn đoán cast và chặn nối nháp cũ. Kiểm gói QA khi ngắt kết nối, checksum, MAX_TOKENS và giới hạn hai lần sinh. Không gửi lại khi kết quả chưa rõ. |
| 04 · Refs #725 | fix/verify-outline-before-writer · dự kiến 250–450 dòng | Phát lại #813, #827, #852. Tách lọt, chặn nhầm, chưa rõ. Khoanh vùng hành động và ký tự hỏng trên mẫu công khai. Giữ 12/12 đúng và chặn 32/32 sai #704. Không dùng đáp án kín để chỉnh luật. |
| 05 · Refs #353 | docs/verify-story-to-pdf · dự kiến 120 dòng | Chỉ sau 04. Kiểm triển khai, SHA, cấu hình, quota và trace. Một lô 4+2 v1 mới, cùng model và prompt. Đối chiếu v1.1 riêng trên cùng văn bản. |

## Cách kiểm

1. SQLite tạm, tắt dotenv, dùng provider giả. Chạy từng nhóm mới trước và sau sửa bằng pytest. Kỳ vọng đỏ đúng lỗi rồi xanh. Với PR tích hợp kiểm lại trên dev trước ghép, sau ghép và cả trường hợp đã được dev sửa. Không thay đổi golden.
2. Chạy hồi quy backend, typecheck, lint, test, build frontend, mobile 320/390 px và diff. Xác minh PR, CI và SHA trước merge khi có quyền. Chốt nền mới sau squash cho PR phụ thuộc.
3. So khớp bước, input, prompt và schema trước khi dùng lại phản hồi cũ. Đếm riêng bản bị loại. Dừng tại bước khác đầu tiên, không coi phát lại là sinh mới.
4. Trước chạy thật cần quyền và ít nhất 96 lượt miễn phí, Gemini Developer Flash-Lite, billing tắt. Giữ 180 giây mỗi yêu cầu, tối đa 16 lượt mỗi ca gồm retry, dự kiến 150–300 nghìn token. Không chạy bù, không góp ý tay. Dừng khi sai SHA, mất trace, vượt trần hoặc có nguy cơ gọi trùng.
5. Đạt khi 6/6 liền mạch, 58/58 mốc, 13/13 điểm cắt trên đúng bản áp dụng, 6 PDF khớp phiên bản và khối Writer, 120–180 giây từng phim, không lặp thoại và đối soát 100% lượt gửi. Báo riêng kỹ thuật, chất lượng, thời lượng, token, độ trễ và lỗi dịch vụ. Giữ issue mở khi thiếu bằng chứng.

Khi nguồn đổi, chặn nhầm hoặc lỗi checkpoint, dừng mở rộng. Giữ nháp cũ đọc được. Nếu đã phát hành, hoàn tác phần gây lỗi bằng PR riêng, kiểm nguồn, nháp, số lượt, trace và PDF trên bản khôi phục trước khi tiếp tục. Không ghi dữ liệu QA riêng vào Git.

## 06 · Xác minh lời thỏa thuận trước động tác chung

PR 5 · `fix/verify-scene-action-state` → `dev`, nền ban đầu `bbd4a870`, cập nhật lên `ffd03d1e5514d4548fae4e7d6b9401e778a4fb82` sau #871. Refs #725, #353. Phạm vi còn thiếu trên cả nền và #871 là lời đề nghị phối hợp gián tiếp chỉ được đáp lại bằng cử chỉ trước khi nhấc. Dùng cùng bộ kiểm dàn cảnh và Writer. Giữ chỗ cho Writer khi dàn cảnh chưa mô tả cuộc trao đổi, chấp nhận lời xác nhận và tôn trọng brief cho phép im lặng. Kiểm đỏ rồi xanh bằng `python -m pytest -q tests/test_indirect_coordination.py`. Tách phép kiểm này khỏi thay đổi nhận biết vật và hành động của #871. Chi phí AI của phần ngoại tuyến là 0 lượt.

Tiếp tục trên #872 sau `f03844d3`. Kiểm riêng nguồn của phần việc phụ ở ca 02 và thứ tự nhận ra hai vật ở ca 03. Dùng lại quyết định của `motion_decisions` cho đề xuất, tự sửa, bản ghép và Writer. Không khóa lựa chọn sáng tác khi sinh mới. Dùng `python -m pytest -q tests/test_scene_prerequisites.py tests/test_action_order_and_scene_dialogue.py tests/test_outline_action_sequence.py` và đối chứng lô có nhãn. Chỉ kiểm bản lưu ngoại tuyến, không đổi bộ chấm hoặc thêm lượt gọi.

Dự toán cập nhật 400–460 dòng cho PR 5. [Nội dung PR](pr-5-body.md) và [kết quả phát lại](offline-p0.md). Áp dụng kiểm thử và điều kiện khôi phục ở trên. Tách phần Critic sang nhánh độc lập.

## 07 · Phát lại lô 41 lượt trên 4abdf1d2

Refs #725 và #356. Nhánh `fix/verify-pull-and-critic-evidence` vào dev, nền ban đầu `e9fdc33c`, cập nhật lên `031ec0d8` sau #917, dự kiến 300–430 dòng. Dùng bản chụp bốn ca công khai. Khớp khóa từng yêu cầu trước khi phát lại. Tách kiểm phản hồi giả nếu schema đổi. Không dùng ca A/B để chỉnh luật, không gọi mạng hoặc chạy staging.

- Kiểm hai lần kéo qua tay nắm bằng kết quả quan sát được, tách ý định khỏi hành động. Làm rõ phản hồi sửa khi thiếu xác nhận hoặc chưa chứng minh điểm dừng. Không sửa nội dung thay tác giả.
- Chỉ chọn một ID nguồn cho mỗi trích dẫn Gemini. Bảo toàn kiểm tra trích dẫn cũ, phạm vi thẻ, lời nói, nguồn và nhãn trước khi hiển thị. Giữ giới hạn gửi và khóa checkpoint cũ khi chính sách thay đổi.
- Đỏ rồi xanh bằng `python -m pytest -q tests/test_grip_and_cut_repair.py tests/test_gemini_decision_sources.py tests/test_critic_final_cut.py`. Kiểm toàn bộ backend, frontend và mobile. Dừng nếu cho qua hành động sai hay nhận xét thiếu nguồn. Nếu cần hoàn tác, revert thay đổi trên dev bằng PR riêng, kiểm lại nháp cũ và bộ hồi quy.

[Phạm vi, phát lại và giới hạn của PR 6](pr-6-body.md).

## 08 · Thẻ liên quan của Critic Gemini

Refs #356 và #353. Nhánh `fix/critic-related-source`, đích dev, nền `45c5ccb756657ace9fed3e5dc7e6225799705bfa`. Dự kiến 180–310 dòng gồm kiểm thử. [PR 7](pr-7-body.md).

- Phát lại ca 02 của af167c68 với phản hồi lưu riêng. Giữ nguyên quyết định, thẻ chính và trích dẫn. Cho Gemini chỉ rõ khi nào cần dẫn thẻ bổ sung đầu tiên của cùng quyết định. Chặn nguồn trùng, sai phạm vi, thiếu, nhầm hàng và mã nội bộ. Không đoán thẻ thay cho tác giả hay sửa phản hồi đã lưu.
- Kiểm đỏ rồi xanh bằng `python -m pytest -q tests/test_gemini_related_source.py tests/test_gemini_decision_sources.py tests/test_critic_source_cards.py tests/test_critic_card_alignment.py tests/test_critic_final_cut.py tests/test_plan_review_constraints.py tests/test_recover_plan_review.py` trên SQLite tạm, chặn mạng. Kiểm thêm bộ backend, frontend và mobile. Giữ kiểm thẻ lân cận, tương thích hồ sơ cũ và mã khóa cấu hình. Không tăng số lần gọi.
- Nếu lộ ID, đổi nguồn, cho qua lời góp ý sai hoặc nối cấu hình cũ thì dừng. Giữ bản hiện hành, hoàn tác bằng PR riêng nếu đã phát hành. Kiểm dịch vụ độc lập với tối đa ba mẫu hư cấu, cách nhau ít nhất 60 giây, billing tắt. Dừng khi lặp 503, gặp 429 hoặc không rõ trạng thái. Không chạy lại nghiệm thu.

## 09 · Hai nguồn trong lời nhận xét của Gemini

Refs #356 và #353. [PR 8](pr-8-body.md) từ `fix/critic-feedback-references` vào dev, nền `0029bc3e532f3104497fc58daa9cb39666d2f747`. Dự kiến 200–340 dòng.

- Phát lại riêng ca 02, so khớp khóa yêu cầu và phản hồi đã lưu. Xác nhận lỗi trước sửa rồi đòi hỏi cùng phản hồi tạo được góp ý với hai trích dẫn chính xác. Không đổi brief, nguồn, câu trích, điểm chấm hoặc bản ghi của provider.
- Chỉ diễn đạt lại vị trí có căn cứ trong bản hiển thị của Gemini. Nếu thiếu liên kết thứ hai, yêu cầu nhận xét và lý do của cùng quyết định cùng chỉ ra đúng hai nguồn có cấu trúc. Giữ bộ kiểm mã nội bộ, nguồn đang hiển thị, điểm cắt và đề xuất an toàn. Dừng nếu lộ mã, đoán thẻ hoặc đổi ý tác giả.
- Chạy `python -m pytest -q tests/test_gemini_feedback_references.py` trước và sau sửa, bộ liên quan, toàn backend, frontend và mobile. SQLite tạm, tắt mạng khi phát lại, không gọi model. Nếu hồi quy, giữ bản đang phục vụ và hoàn tác bằng PR riêng sau khi được phép. Không chạy lại staging.

## 10 · Hai câu trích gắn nhãn thẻ trong một nhận xét

Refs #356 và #353. [PR 9](pr-9-body.md) từ `fix/critic-quoted-sources` vào dev, nền `cb77229ff624d411cc32b0316650a6020bf9ba59`. Dự kiến 150–260 dòng.

- Phát lại ngoại tuyến ca 02 với cùng khóa yêu cầu, phản hồi gốc và bản ghi chuẩn hóa. Trước sửa nhận `invalid_quote`. Sau sửa yêu cầu đúng hai đích, đúng thứ tự, nguyên văn, không đổi đề xuất, dữ liệu gốc hoặc số lượt. Đối chứng ca cũ của 0029bc3e.
- Đối chiếu nhãn trong bản thảo với câu trích và lý do của cùng quyết định. Giữ mọi kiểm tra khi xuất bản. Không suy ra nguồn từ thứ tự mảng hỗ trợ. Dừng nếu lộ mã, sửa nhầm đoạn, nhận nguồn mơ hồ hay nới giới hạn của tác giả. Khi cần hoàn tác, gỡ riêng thay đổi này và kiểm lại cả hai bản lưu.
- Chạy `python -m pytest -q tests/test_critic_quoted_sources.py` trước và sau sửa, kiểm thử Critic, backend, frontend và mobile trong môi trường cách ly. Không gọi model, không chạy staging. Chờ yêu cầu riêng để nghiệm thu.

## 11 · Kiểm chứng nhận xét có ba nguồn

Refs #356 và #353. [PR 10](pr-10-body.md) từ `fix/critic-multiple-sources` vào dev, nền `91f6fecbdd9f89b7efc85bee040fd7c62892edde`. Dự kiến 230–380 dòng.

- Phát lại ngoại tuyến ca 02 trên ba bản lưu 0029bc3e, cb77229f, 91f6fecb. Hai bản đầu phải giữ nguyên cặp nguồn. Bản cuối tái hiện `invalid_card`, sau sửa cần nhận được đủ ba nguồn, đúng trích dẫn và thứ tự, giữ nguyên đề xuất. Bảo toàn cả phản hồi gốc và bản ghi chuẩn hóa. Không gửi lại yêu cầu.
- Giữ nguồn chính được quyết định chọn. Đòi hỏi các mã thẻ hiển thị thuộc cùng quyết định, cùng đoạn, trùng đúng các vị trí được dẫn và có trích dẫn kiểm chứng được. Không đoán theo thứ tự mảng. Giữ kiểm tra ý định, điểm dừng, mã nội bộ và trường hợp thiếu nguồn.
- Nới giới hạn đích từ hai lên ba tại API và trình đọc của giao diện, giữ giới hạn cũ cho dữ liệu gửi tới model. Tác giả được xem từng nguồn, chọn một đoạn để sửa. Nếu nguồn sai, không cho điều hướng hay ghi đè. Nếu lộ mã hoặc gắn sai nguồn, dừng mở rộng và hoàn tác đồng bộ hai phía khi được phép.
- Đỏ rồi xanh với `python -m pytest -q tests/test_critic_multiple_sources.py` và kiểm thử liên kết giao diện. Chạy hồi quy backend, frontend, trình duyệt và mobile cách ly. Không gọi Gemini hay staging. Giữ billing tắt.

## 12 · Đối chiếu nguồn thiếu khi nhận xét một hành động lặp

Refs #356 và #353. [PR 11](pr-11-body.md) từ `fix/critic-missing-source` vào dev, nền `877663b7fee2ecc3439fffa426c013751f276ec7`. Dự kiến 180–320 dòng.

- Phát lại ngoại tuyến ca 02 trên cả phản hồi gốc và bản ghi chuẩn hóa của 0029bc3e, cb77229f, 91f6fecb và 877663b7. Bản cuối phải tái hiện `invalid_card` trước sửa. Sau sửa cần lần lượt 2, 2, 3, 2 nguồn chính xác.
- Chỉ bổ sung liên kết hiển thị khi nhận xét chỉ rõ hai vị trí, cùng một phần bản thảo, đúng thứ tự. Đối chiếu nội dung lặp với cả hai thẻ, ràng buộc đang xét và lý do. Không tự chọn nguồn khác khi thiếu căn cứ. Giữ nguyên bản thảo, đề xuất, quyết định tác giả, phạm vi sửa, prompt và phản hồi đã lưu.
- Chạy `python -m pytest -q tests/test_critic_missing_source.py` trước và sau khi sửa, sau đó hồi quy Critic, backend và frontend trong môi trường cách ly. Dừng nếu lộ mã hoặc gắn sai nguồn. Khi cần khôi phục, hoàn tác riêng phần hiển thị của PR rồi phát lại các ca cũ. Không gọi model, không bật billing. Báo trước khi chạy staging.

## 13 · Kiểm lời phối hợp, thao tác có hướng và nguồn nhận xét

Refs #725, #356, #353. [PR 12](pr-12-body.md) từ `fix/outline-and-critic-evidence` vào dev, nền `9af545cf3f6c0ceed5268a978b057b1083545f5b`. Dự kiến 250–420 dòng.

- Phát lại ngoại tuyến ca 04–06, so khóa từng yêu cầu tới điểm rẽ đầu tiên. Kiểm riêng các đề xuất đã lưu. Phân biệt lỗi dịch vụ, lỗi nhận diện và bản thực sự thiếu hành động. Giữ kiểm người, thứ tự, đích chuyển, trạng thái trước điểm cắt và lỗi ký tự.
- Chỉ diễn đạt lại nhãn của một nguồn khi trích dẫn có căn cứ. Nếu nhãn ngoài mạch truyện dẫn sai, chỉ khôi phục nhận xét tích cực có một đích duy nhất, xác nhận được bằng cả quyết định và lý do. Không sửa phản hồi gốc, không đoán khi mơ hồ.
- Chạy đỏ rồi xanh với `python -m pytest -q tests/test_outline_and_critic_evidence.py`. Kiểm toàn bộ backend, frontend, mobile cách ly và đối chứng ca 02. Không dùng dữ liệu kín để chỉnh prompt, không gọi model, không bật billing. Dừng nếu lọt nguồn sai hoặc nối nháp cũ. Hoàn tác bằng revert và phát lại ngoại tuyến nếu cần.
