# Từ chuyển biến tác giả đến PDF · P0 01–18

**Sau #1019 · G0 chưa đạt** · [Ứng viên `7268a1e8`](next-p0.md#g0-candidate) chờ xác minh hai image và hai cờ trên từng backend. Kiểm [nối nháp giữa các bản cùng v7](next-p0.md#g0-v7-cross-sha) trước khi khóa lô 4+2.

**Lịch sử G0 sau #1010** · [Chọn bản theo SHA](next-p0.md#g0-versions). #1012 dùng v6 và Writer v56. #1015 chuyển sang v7 và Writer v57. #1014 và #1017 giữ các số phiên bản này nhưng đổi [hành vi Story Plan và Critic](next-p0.md#g0-behavior-v7). Chưa chạy lô sáu phim trên mốc mới.

**Lịch sử sau #998 · `67ae4417`** · [Phiếu v4 → v5](next-p0.md#g0-repair-1003) áp dụng cho #1003, Writer v55. Đối chiếu #999 khi chấm Critic. Giữ #1004 trong phép thử riêng, cờ tắt. Chờ cấu hình thực chạy và sáu ca mới.

**Lịch sử sau #995 · `bb5d6293`** · [Mục 18](pr-17-body.md) đã vào dev với `36/2/4`. Trước lô mới, kiểm [chuyển v3 → v4](next-p0.md#g0-repair-995) và [ca 06](next-p0.md#g0-critic-995). Chưa xác nhận cấu hình thực chạy hoặc chấm phản hồi mới của Gemini.

**Mốc #991 · `a534bd0d`** · [S3](../scene-voice-regression/plan.md) đạt 60/60 ca giả lập. Giữ kết quả riêng theo từng model.

**Sau #988 và #975 · `9741b083`** · [Kiểm Scene Craft theo model](next-p0.md#g0-scene-craft) và [nháp khác cấu hình](next-p0.md#g0-repair-975) trước khi chọn bản chạy. Mã nguồn tại mốc này dùng `36/2/3`. Giữ nguyên kết quả các mục 01–17.

**01/01/2027 · G0 chưa đạt** · [#971](../story-address-evidence/plan.md) và [mục 17 · #972](pr-16-body.md) đã vào dev. [Kiểm Critic](next-p0.md#g0-critic-971-972) trên cả bằng chứng xưng hô và hành động ở đoạn kế tiếp. [Mốc 36/2/2 tại #972](next-p0.md#g0-repair-975) chỉ dùng đối chiếu lịch sử.

**Ca 06 · Dàn cảnh** · [Mục 16 · #962](pr-15-body.md) nâng `author_scene_policy` lên 36. Ca 06 qua kiểm cảnh 1 và 2 ở đầu vào thực tế của bộ kiểm trên cả hai phản hồi đã lưu. Sau lần tạo đầu tiên, luồng dừng trước khi gửi `outline_cut_review` vì thiếu bản ghi. Chưa kiểm Writer hoặc PDF. [Chọn cấu hình nghiệm thu sau #995](next-p0.md#g0-candidate) trước khi chạy lô mới. Dùng [phiếu xác minh hai cờ](next-p0.md#g0-backend-flags) cho từng backend. Thiếu trường trong API chưa chứng minh cờ tắt.

**Sau [#953](https://github.com/thomasMinh1995/firstframe-ai/pull/953) · Mục 15 đã vào [dev bf83ade4](https://github.com/thomasMinh1995/firstframe-ai/commit/bf83ade4ca072f6015dd57baf2e736adf1417471)** · [Kết quả ngoại tuyến](pr-14-body.md) gồm 4.124 kiểm thử trên 69 tệp. Bộ 96 kiểm thử có phần giao, không cộng dồn. Khi phát lại 9 phản hồi gốc và đã chuẩn hóa của các ca 02, 04, 06, cả 18 lượt khớp khóa Planning và Critic. Ca 06 không lộ mã nội bộ. Góp ý vẫn có vấn đề về nội dung và chưa được áp dụng.

**Giới hạn #725 tại #953** · Đã nhận diện thao tác gõ phím tại vị trí mở đầu. Vẫn phải thử trước khi gặp trở ngại ở cảnh 1 và chuyển cả thiết bị ở cảnh 2. Dừng phát lại khi khóa của yêu cầu sửa đã thay đổi. Chưa xác minh Writer và PDF. Xem [điều kiện G0 hiện hành](next-p0.md#g0-candidate) trước khi chạy lô mới.

**[Sau #955](https://github.com/thomasMinh1995/firstframe-ai/pull/955)** · Tích hợp tại `c79c96c5`. [Kết quả #803](../outline-repair-diagnostics/plan.md) giữ 30/30 quyết định của hàm kiểm cục bộ. Trên 10 bản phát lại, số bản bị chặn vẫn là 7. Cả hai bản sai hướng đều được nhắc kiểm hướng, trước đó 0/2. Chưa đo tỷ lệ sửa thành công. Chọn bản nghiệm thu có chính sách sửa dàn cảnh v2 và kiểm các lượt đang dở trước lô mới.

**[Nghiệm thu G0 · 31/12/2026](../feature-film-screenwriting/g0-g1-96d16c6f.md#g0)** · Chưa đạt. Chỉ kiểm ngoại tuyến vì chưa có lịch dùng riêng hạn mức Gemini. Bộ 4+2 khớp trên #948 và #949. 1.672 bài backend trên #948 và 631 bài Critic, chỉnh sửa trên #949 đạt. BK-07 mở rộng còn lệch nhãn. Chưa kiểm trực tiếp tự nối 503, góp ý mới hoặc lô sáu phim. Xem [điều kiện chạy lại](next-p0.md#g0-replay).

**G0 · 31/12/2026 · Chưa đạt** — #917, #919, #922 và [#924](https://github.com/thomasMinh1995/firstframe-ai/pull/924) đã tích hợp. [Staging #924](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52786362143/job/163389061417) thành công. [Ca 02](next-p0.md#case02-924) trên `cb77229f` xuất PDF khớp 16/16 khối nhưng Critic chưa hoàn tất (`invalid_quote`) và v1 trượt từ Story Plan. [Ca 02 trước sửa](next-p0.md#case02-922) gặp `invalid_card`. [#925](https://github.com/thomasMinh1995/firstframe-ai/pull/925) đã vào dev tại `91f6fecb`, [staging #925](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52890651735/job/163742321620) thành công. Phát lại phản hồi cũ đã khớp hai trích dẫn. [Ca 02 mới trên #925](next-p0.md#case02-925) có góp ý bị chặn do `invalid_card`, v1 thiếu `2/action-2` từ Story Plan. Một lỗi 503 khi viết cảnh 2 đã phục hồi sau đó. [Critic ba nguồn](next-p0.md#critic-three-sources) trong [#927](https://github.com/thomasMinh1995/firstframe-ai/pull/927) đã tích hợp tại `877663b7`, đạt 77/77 kiểm thử và 6/6 lượt phát lại ngoại tuyến. Lượt [staging #927](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52897908428) thành công trên `877663b7`. Ca 02 trên `877663b7` còn thiếu liên kết phụ. [Đối chiếu hành động lặp](next-p0.md#critic-missing-source) trong [#929](https://github.com/thomasMinh1995/firstframe-ai/pull/929) đã vào `07c3cb24`, đạt 114/114 kiểm thử và 8/8 lượt phát lại ngoại tuyến. Lượt [staging #929](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52903845910) thành công trên `07c3cb24`. Còn kiểm trên phản hồi mới. Giữ riêng các ca chẩn đoán và [điều kiện lô mới](next-p0.md#g0-replay). [G2](../feature-film-screenwriting/plan.md#g0) vẫn chờ nghiệm thu.

**Sau [#931](https://github.com/thomasMinh1995/firstframe-ai/pull/931)** — [dev 846e7872](https://github.com/thomasMinh1995/firstframe-ai/commit/846e78720889fe8e319b5fd80834cf88ae1237c7) đã tích hợp mục 13. Lượt [staging #931](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314361) trên `846e7872` đã thành công, gồm kiểm tra Compose, triển khai và kiểm tra HTTPS. [#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932) đã vào `cdb03310` và giữ nguyên backend. Đối chiếu SHA thực chạy trước lô mới. Xem [ca 04–06](next-p0.md#critic-931). Chờ đầu ra mới cho #725, #356 và lô độc lập 6/6 theo v1 của #353.

**G0 · Phục hồi dịch vụ** — [#933](https://github.com/thomasMinh1995/firstframe-ai/pull/933) đã vào [dev d108643b](https://github.com/thomasMinh1995/firstframe-ai/commit/d108643bc7684f35ce8d56cd3f0c4d18b8ffc8e2) (1/5). FirstFrame chỉ ghi thời điểm sớm nhất có thể thử lại khi Gemini Developer API trả 503 rõ ràng. Bước này chưa tự gửi lại. Theo báo cáo #933, bản `69f8b7ee` đạt 284/284 ca mở rộng với provider giả và 62/62 ca Chrome. Chưa nghiệm thu Gemini thật. Trên `d108643b`, [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386759), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386671) và [Compose](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386679/job/163848606307) đã đạt. Lượt [staging #933](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386679) đã thành công. Tách lô [thử phục hồi 503](https://github.com/thomasMinh1995/firstframe-ai/blob/d108643bc7684f35ce8d56cd3f0c4d18b8ffc8e2/docs/plans/ai-reliability-recovery/plan.md#L58-L63) khỏi sáu ca #353. Nếu được duyệt thử tự nối, tắt thử lại ở trình chạy và đối soát từng lần gửi. Không ghép điểm hoặc dùng chung dự phòng 96 lượt.

**G0 · Sau #938** — Chuỗi [phục hồi 503](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/plans/ai-reliability-recovery/plan.md#L58-L77) đã tích hợp đủ 5/5 bước qua [#933](https://github.com/thomasMinh1995/firstframe-ai/pull/933), [#935](https://github.com/thomasMinh1995/firstframe-ai/pull/935), [#936](https://github.com/thomasMinh1995/firstframe-ai/pull/936), [#937](https://github.com/thomasMinh1995/firstframe-ai/pull/937), [#938](https://github.com/thomasMinh1995/firstframe-ai/pull/938). Lượt [staging #938](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52932861506) đã thành công. Cờ `FIRSTFRAME_DRAFT_AUTO_RETRY` mặc định tắt. Đã đạt 8 ca PDF và 7 ca Chrome trong [kiểm thử cách ly](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/testing/draft-503-recovery.md#L19-L40) với provider giả. Chưa có bằng chứng nghiệm thu Gemini thật. Giữ lô thử phục hồi riêng với sáu dự án G0 của #353, không cộng điểm hoặc dùng chung dự phòng 96 lượt. G0 vẫn cần sáu đầu ra mới theo v1 trên cùng SHA, kiểm riêng #725 và #356.

**Bổ sung sau #917** — [Mục 07 trên dev](https://github.com/thomasMinh1995/firstframe-ai/blob/af167c688114e2441702bf61f2a6d07a7cdf2957/docs/plans/verify-story-to-pdf-p0/plan.md#L31-L39) kiểm hai lần kéo và thẻ nguồn của Critic. Khi [đối chiếu tài liệu](../feature-film-screenwriting/plan.md#preserve-local), giữ mục này cùng biên bản ngoại tuyến.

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

## 14 · Liên kết tên thẻ và ràng buộc trong nhận xét

Refs #356, #353. [PR 13](pr-13-body.md) từ `fix/critic-linked-references` vào dev, nền `3696028cf072173302d26a0c749e8b6625e33283`. Dự kiến 120–230 dòng.

- Phát lại ngoại tuyến ca 06, so khóa Planning và Critic. Chỉ đổi cách hiển thị khi nhãn, mã thẻ, trích dẫn có cấu trúc và quyết định tác giả khớp nhau. Giữ nguyên đánh giá, đích sửa, trích dẫn và bản ghi gốc. Từ chối nhận xét mơ hồ. Dùng ví dụ hư cấu để hồi quy, không chỉnh prompt từ ca kín.
- Chạy đỏ rồi xanh với `python -m pytest -q tests/test_critic_linked_references.py`. Kiểm các phản hồi ca 02, 04 và 06 đã lưu, backend, frontend và mobile cách ly. Nếu mất nguồn hoặc lộ mã thì dừng và hoàn tác riêng thay đổi hiển thị.
- Tách kiểm Gemini Developer khỏi nghiệm thu. Tối đa ba mẫu hư cấu, mỗi mẫu cách nhau trên 60 giây, dự trù khoảng 120 token/mẫu theo lần trước. Kiểm hạn mức và billing tắt. Dừng khi 503 lặp lại, gặp 429 hoặc không rõ trạng thái. Chờ xác nhận trước khi chạy lại staging.

## 15 · Kiểm tham chiếu trong đề xuất sửa và hành động tại bàn

Refs #356, #725, #353. [PR 14](pr-14-body.md) từ `fix/critic-edit-and-opening` vào dev, nền `393bb0188b62ceb945ab8bca6b913a9082889365`. Dự kiến 140–250 dòng.

- Phát lại ngoại tuyến ca 06, so khóa Planning, Critic, tạo cảnh và yêu cầu sửa tới chỗ khác đầu tiên. Kiểm cả phản hồi gốc và bản chuẩn hóa. Giữ nguyên bản thảo, phản hồi, quyết định và đích sửa. Chỉ hiển thị nhãn đọc được khi cùng nguồn được chứng minh trong nhận xét và đề xuất. Không đoán khi có xung đột.
- Dùng ví dụ hư cấu để kiểm thao tác gõ phím gắn đúng người, công cụ và vị trí mở cảnh. Không suy diễn chuyển cả thiết bị từ việc nhấc một bộ phận. Kiểm thứ tự và điểm cắt riêng. Đổi phiên bản quy tắc cảnh, giữ nháp cũ đọc được và chặn nối tự động.
- Chạy đỏ rồi xanh với `python -m pytest -q tests/test_edit_and_opening.py tests/test_author_action_sequence.py`. Kiểm hồi quy backend, frontend và mobile cách ly. Dừng khi gắn sai nguồn, lộ mã, bỏ qua hành động thiếu hoặc nối nháp cũ. Có thể hoàn tác riêng PR và kiểm lại các phản hồi. Không gọi model, không bật billing. Chờ xác nhận trước khi nghiệm thu staging.

## 16 · Phân biệt ánh sáng ban đầu với tác động sau lần thử

**Đã vào dev qua [#962](https://github.com/thomasMinh1995/firstframe-ai/pull/962) tại `e756f900`** · Nhóm tập trung từ 92/99 lên 99/99, nằm trong 6.204/6.204 kiểm thử hồi quy. Đối chứng `393bb018` vẫn chặn cả hai cảnh thiếu hành động. Nháp theo quy tắc 35 còn đọc được, không nối bằng quy tắc 36.

Refs #725, #353. [PR 15](pr-15-body.md) từ `fix/outline-obstacle-timing` vào dev, nền `c79c96c5d947787a2057b9299d25d79335f57230`. Dự kiến 140–260 dòng.

- Phát lại ca 06 đã lưu từ bf83ade4. Khớp khóa trước khi dùng phản hồi, đánh giá độc lập cả hai bản và dừng khi yêu cầu tiếp theo đổi. Giữ nguyên dữ liệu gốc, không chỉnh prompt hoặc dùng đáp án kín để sửa luật.
- Chỉ phân biệt bối cảnh ban đầu khi có bằng chứng sau thao tác về đúng nguồn cản, ánh sáng và tác động lên vật vừa dịch. Kiểm cả câu bị động, phủ định, giả định, sai người, đổi vật, tác động sớm, thứ tự và điểm dừng. Không tự viết lại hành động. Đổi phiên bản quy tắc để tránh nối nháp theo hai cách kiểm khác nhau.
- Chạy `python -m pytest -q tests/test_obstacle_timing.py tests/test_author_action_sequence.py` trước và sau sửa, hồi quy dàn cảnh, frontend và mobile cách ly. Dừng nếu lọt tác động sớm hoặc mất dữ liệu. Nếu cần, hoàn tác riêng PR và phát lại. Giữ billing tắt, không gọi model, báo trước khi chạy staging.

## 17 · Mã thẻ trong nhận xét không có dấu trích dẫn

**Đã vào dev qua [#972](https://github.com/thomasMinh1995/firstframe-ai/pull/972) tại `49aaf021`** · Kiểm thử tập trung tăng từ 72/76 lên 76/76, đã gồm trong 2.570/2.570 hồi quy. Trong 15 bản ghi, 3 lệch khóa được loại trước khi phát lại. Trong 12 bản khớp, cả hai dạng phản hồi của ca lỗi đều hết `invalid_card`, 11 bản khác giữ nguyên kết quả.

**Ca 06 · Critic** · Bản lưu từ `e756f900` giữ nguyên kết luận chưa đạt của Critic và một đích sửa. [Chờ phân xử nội dung](next-p0.md#g0-critic-971-972) vì hành động có thể đã đủ ở đoạn kế tiếp. Kết quả này không đưa lượt phát lại dàn cảnh của mục 16 qua `outline_cut_review`, Writer hay PDF.

Refs #356, #353. [PR 16](pr-16-body.md) từ `fix/critic-card-label` vào dev, nền `31b5cb0ec16e1ffe01a7a1ecbe96b4a2a41ced75`. Dự kiến 100–200 dòng.

- Phát lại ngoại tuyến phản hồi ca 06 từ e756f900. Kiểm khóa yêu cầu, cả phản hồi gốc và dữ liệu đã xác thực. Chỉ dùng ví dụ hư cấu trong kiểm thử. Không đưa phản hồi hoặc dữ liệu giữ riêng vào Git.
- Chỉ đổi nhãn vị trí trong bản hiển thị khi nhận xét và lý do đối chiếu cùng dẫn đúng thẻ chính, nêu đủ nội dung của thẻ đó. Giữ đánh giá, ràng buộc, đề xuất, nguồn và đích sửa. Tiếp tục từ chối mã sai, mã nằm trong lời trích, nội dung mơ hồ hoặc chỉ có ở thẻ bổ trợ.
- Trước và sau sửa, chạy `python -m pytest -q tests/test_critic_card_label.py tests/test_edit_and_opening.py tests/test_critic_linked_references.py`. Kiểm hồi quy các dạng dẫn nguồn cũ, luồng bản nháp, frontend và mobile cách ly. Dừng nếu lộ mã, đổi đích sửa hoặc sửa bản ghi gốc. Có thể hoàn tác riêng PR và phát lại. Không gọi Gemini, giữ billing tắt, báo trước khi chạy lại staging.

## 18 · Đối chiếu hành động kế tiếp và thứ tự khi sửa dàn cảnh

Refs #356, #725, #353. [PR 17](pr-17-body.md) từ `fix/critic-quote-and-obstacle` vào dev, nền `9741b083b83d15d754a0d14c62f2067b38a541bd`. Dự kiến 180–330 dòng.

- Phát lại ca 06 của 49aaf021, kiểm cả hai dạng phản hồi và hai lần kiểm cảnh. Chỉ dùng ví dụ hư cấu trong Git. Chạy kiểm thử mới trước và sau sửa, hồi quy Critic, dàn cảnh và khôi phục nháp. Xem lệnh trong thân PR.
- Nếu đề xuất thay đoạn chính bằng chính hành động đã có ngay sau đó, chỉ nêu câu hỏi khi xác minh được nguồn, vị trí và yêu cầu gốc. Không báo đạt, không tự sửa hoặc yêu cầu lặp hành động. Từ chối nguồn sai và không suy diễn thay tác giả.
- Gắn thứ tự từ nguồn vào lần sửa duy nhất khi thiếu lần thử hoặc thiếu hệ quả sau lần thử. Không nới điều kiện duyệt, không thay cảnh đúng. Tăng phiên bản chính sách sửa, tránh nối nháp bằng hai quy tắc.
- Dừng nếu đổi bản ghi, mất ràng buộc, nhận sai người, lọt thứ tự sai hoặc gọi lại model. Hoàn tác riêng thay đổi và kiểm lại các đối chứng khi cần. Không gọi Gemini, không đổi billing. Báo trước khi nghiệm thu lại.
