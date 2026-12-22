# Kế hoạch cải thiện kiến trúc sáng tác Firstframe và đánh giá lại Qwen 2.5

**Kế hoạch ngày 19/12/2026 · 20 PR vào `dev` · Đã squash PR 1–11. Đang triển khai PR 12–17. Chưa đo lại G2.** Nền đã kiểm trên GitHub là [`070734c727a27c0e75b5e6f4e29cd813343707e6`](https://github.com/thomasMinh1995/firstframe-ai/commit/070734c727a27c0e75b5e6f4e29cd813343707e6). Giữ `FIRSTFRAME_BILINGUAL_AI` tắt mặc định. Phạm vi là cải thiện cách sản phẩm giữ ý tác giả và kiểm chứng hai cấu hình Ollama cục bộ. Không thay `main`, production, model mặc định hay cờ giao diện.

[Thiết kế kỹ thuật](kien-truc.md) · [Cách đo G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md) · [Các mẫu thân PR](./) · [Giai đoạn 2 đã triển khai](../bilingual-workflow/giai-doan-2.md)

## 1. Quyết định thiết kế

**Ưu tiên giữ đúng câu chuyện từ đầu nguồn.** Mỗi quyết định phải gắn với đoạn tác giả đã viết, cảnh áp dụng và trạng thái cần giữ. Kiểm mâu thuẫn trước khi lưu và trước khi dùng làm nguồn tiếp theo. Thu hẹp việc giao cho model ở khung ngắn, góp ý và sửa một câu. Đo độc lập chất lượng bản sinh, hiệu quả bộ kiểm và khả năng hoàn tất toàn luồng.

| Dữ liệu đã quan sát | Giả thuyết cần kiểm | Bằng chứng quyết định và PR |
|---|---|---|
| 3B đạt 0/32 ở G2 và 0/32 xác nhận. Chỉ 1/32 và 2/32 xong kỹ thuật | Điểm tổng che nhiều bước lỗi khác nhau | PR 1–5 khóa công cụ, ghi cả lỗi ban đầu và lỗi kéo theo. Đo B0 mới cho từng model |
| 629/629 lần gọi có đúng đích. 19/24 khung có lựa chọn mở tự chốt thay tác giả | Chỉ dẫn tiếng đích chưa đủ để giữ sự kiện qua các bước | PR 6–11 kiểm người, vật, thứ tự, lời khóa và điểm dừng trước khi truyền tiếp |
| Với cùng 5 bản có thoại trái lệnh, thay dấu phẩy bằng dấu chấm làm số lần chặn tăng từ 0 lên 5 | Quy tắc đang phụ thuộc cách ngắt câu và phạm vi nguồn | PR 7–8 kiểm cặp cùng nghĩa và cặp mang nghĩa khác. Đếm sai lọt lẫn báo nhầm |
| Anh → Việt đúng tiếng 0/8 trong cả hai đợt, Anh → Anh 8/8 nhưng vẫn sai nghĩa | Lỗi đổi tiếng và lỗi giữ ý cần được sửa và đo riêng | PR 12–13 đo cả từng trường mới và các chi tiết bắt buộc trong khung |
| Góp ý khung hợp lệ chỉ 1/28 và 3/28. Bỏ điều kiện này khi tính lại vẫn có 23/23 lượt xong bị sai nghĩa | Góp ý cần đúng bằng chứng và chịu ít gánh nặng hình thức hơn | PR 14–15 dùng cặp khung đúng/sai và kiểm đề xuất sau sửa, không bỏ kiểm cũ |
| 13/32 yêu cầu sửa thoại chọn đúng khối bị từ chối. Trong 19 bản qua, 5 không đổi, 4 đổi nhưng không ngắn hơn | Model đang phải chép lại dữ liệu mà ứng dụng đã có | PR 16–17 đo số câu ngắn hơn giữ nghĩa, không thay vai và không đè bản người viết |
| Khi thử khung gọn, 3B tăng từ 25 lên 26/64 chi tiết, 7B từ 32 lên 50/64. Cả năm biến thể lập khung đều 0/8 chéo tiếng theo tiêu chí hẹp | 7B có thể hưởng lợi nhiều hơn, chưa đủ căn cứ chuyển mặc định | PR 18–20 đối chứng cùng đầu vào, sau đó kiểm cả hành trình thật cho từng model |

**Phạm vi bằng chứng.** [Báo cáo đã công bố](../../evaluations/writing-language/README.md) đo 3B ở `6a77b5635`. Phần chẩn đoán bổ sung ngày 19/12 đọc 64 hành trình, 629 lần gọi và 129 lần gọi thử riêng (80 khung, 33 góp ý, 16 trực tiếp) do Codex chấm, chưa có độc giả độc lập. Gói bàn giao phân tích trước gồm `phan-tich-qwen-25-3b.md`, `doi-chieu-64-hanh-trinh.csv` và `bang-chung-qwen.zip`. Chẩn đoán không đổi điểm cũ. [#629](https://github.com/thomasMinh1995/firstframe-ai/pull/629) đã sửa công cụ chọn lời thoại và [#633](https://github.com/thomasMinh1995/firstframe-ai/pull/633) đã giữ thêm lý do chặn góp ý. [#634](https://github.com/thomasMinh1995/firstframe-ai/pull/634) đã tách `card_review_guidance` và băm chỉ dẫn riêng cho Gemini. Kế thừa hàm chung, giữ cấu hình và hành vi của Gemini nguyên vẹn.

## 2. Danh sách PR và thứ tự

Số trong bảng là số thứ tự kế hoạch, chưa phải số GitHub. Tên tệp chi tiết là `pr-N-body.md`. Thêm liên kết khi nhập mẫu vào Git trong PR tương ứng. Mỗi mẫu có phạm vi, lệnh kiểm, ca RED → GREEN, nghiệm thu và quay lui. Mọi nhánh bên dưới dùng base `dev`. Cột “Sau PR” là phụ thuộc tối thiểu. Ưu tiên đi theo thứ tự, chỉ bắt đầu phần phụ thuộc sau khi các PR cần thiết đã squash vào `dev` và đã xác nhận SHA mới.

| PR | Công việc · Nhánh | Sau PR | Dự toán + / − | Kết quả cần kiểm |
|---:|---|---|---:|---|
| [1](pr-1-body.md) | Chốt thiết kế và cách chấm · `docs/qwen-g2-protocol` | — | +430 / −0 = 430 | Chốt G2, phạm vi và ngân sách trước khi xem đầu ra mới. |
| [2](pr-2-body.md) | Đo đúng từng model và từng lần gọi · `feat/qwen-g2-profiles` | 1 | +313 / −53 = 366 | Đổi model thật ở cả bốn vai trò, chặn sai digest trước lần sinh đầu. |
| [3](pr-3-body.md) | Khóa ma trận và các bước bắt buộc · `feat/qwen-g2-journeys` | 2 | +360 / −51 = 411 | Giữ đúng 48 lượt riêng mỗi đợt, thiếu bước nào cũng được ghi nhận. |
| [4](pr-4-body.md) | Chấm từng hướng và kiểm lỗi nghiêm trọng · `feat/qwen-g2-scoring` | 3 | +351 / −18 = 369 | Bắt được cả ca 31/32 vẫn trượt, báo riêng hồi quy và G2. |
| [5](pr-5-body.md) | Cô lập cấu hình thử và đo nền B0 · `feat/qwen-writing-profile` | 2–4 | +303 / −46 = 349 | Tắt thử cho kết quả cũ, đổi cấu hình giữa chừng không gửi lại. Đo nền hai model. |
| [6](pr-6-body.md) | Giữ từng yêu cầu kèm đoạn nguồn · `feat/author-intent-evidence` | 5 | +318 / −18 = 336 | Chỉ lựa chọn của tác giả tạo ràng buộc. Truy được nguồn, phiên bản và phạm vi. |
| [7](pr-7-body.md) | Kiểm im lặng, nguyên văn và người nói · `fix/dialogue-scope-and-speaker` | 6 | +299 / −58 = 357 | Dấu phẩy và dấu chấm cho kết quả như nhau. Không áp lệnh cấm sang cảnh khác. |
| [8](pr-8-body.md) | Kiểm hành động, phủ định và điểm dừng · `fix/action-order-and-open-cuts` | 6 | +343 / −45 = 388 | Bắt hành động ngược, lặp, đảo chủ thể hoặc tự chốt cả hai phía của lựa chọn. |
| [9](pr-9-body.md) | Chặn nguồn sai trước khi lưu khung · `fix/verify-plan-before-checkpoint` | 7, 8 | +344 / −61 = 405 | Cùng quy tắc trên luồng tay và nháp. Khung sai chưa thể cấp cho bước sau. |
| [10](pr-10-body.md) | Giữ nguồn đúng khi dàn cảnh và nhận cảnh · `fix/bind-outline-to-intent` | 9 | +319 / −59 = 378 | Bắt xung đột ngay ở đề xuất, kiểm lại khi nhận và giữ nguyên sửa tay. |
| [11](pr-11-body.md) | Giữ ràng buộc qua mọi đường viết cảnh · `fix/validate-scene-against-source` | 10 | +347 / −64 = 411 | Giữ người nói, chuyển vật và điểm cắt sau rút ngữ cảnh, ghép cảnh và nhận bản. |
| [12](pr-12-body.md) | Tách tiếng mới khỏi trích dẫn và thuật ngữ · `fix/generated-language-coverage` | 9–11 | +352 / −54 = 406 | Chặn sai tiếng rõ, ghi nhận phần chưa chắc. Giữ tên và câu xen tiếng có chủ ý. |
| [13](pr-13-body.md) | Thử khung ba mốc cho một khoảnh khắc · `feat/action-first-story-plan` | 9, 12 | +365 / −54 = 419 | Thử một lần sinh, giữ đầu, giữa, điểm dừng cùng tựa và logline, đo đủ chi tiết. |
| [14](pr-14-body.md) | Suy ra trạng thái khi góp ý rỗng · `fix/derive-empty-advice-checks` | 5 | +253 / −34 = 287 | Chỉ suy ra phần hậu kiểm không áp dụng. Giữ mọi kiểm chứng cứ và đề xuất thật. |
| 15 | Kiểm góp ý theo sự kiện và đoạn kết · `fix/ground-critic-in-story-beats` | 6, 8, 13, 14 | +360 / −62 = 422 | Buộc kiểm chứng phần liên quan kể cả kết, giữ một nhận xét có nguồn. |
| 16 | Chỉ yêu cầu AI viết lại một câu thoại · `fix/single-dialogue-replacement` | 7, 11, 12 | +342 / −66 = 408 | Hệ thống sở hữu ID, người nói và bản gốc. Giữ đúng phạm vi đến khi lưu. |
| 17 | Cho tác giả biết phần cần kiểm và cách tiếp tục · `fix/writing-recovery-messages` | 9–16 | +348 / −60 = 408 | Đúng lý do ở đúng phiên bản, không mất nội dung, không tự nhận hoặc gửi lại. |
| 18 | Đo đối chứng trên từng nhiệm vụ · `feat/qwen-paired-probes` | 12–16 | +385 / −19 = 404 | Chạy cặp trên cùng đầu vào, tách tác dụng của model, cấu trúc và bộ kiểm. |
| 19 | Kiểm toàn luồng, quay lui và khóa bản đo · `fix/qwen-writing-compatibility` | 17, 18 | +320 / −60 = 380 | Xác minh G1, API, ma trận, lịch sử, PDF, cấu hình và đóng băng hai ứng viên. |
| 20 | Đánh giá G2, xác nhận và ghi quyết định · `docs/qwen-g2-results` | 19 | +451 / −10 = 461 | Công bố đủ lượt, chi phí, nguyên nhân và khuyến nghị riêng cho từng model. |

**Theo dõi triển khai.** Nền PR 1 là [`9d33ef61c970ee7f20a895eef27e056898daa195`](https://github.com/thomasMinh1995/firstframe-ai/commit/9d33ef61c970ee7f20a895eef27e056898daa195). Giữ các PR phụ thuộc riêng và chỉ squash vào `dev` khi đủ review và CI trên SHA đã kiểm.

| PR | Issue | Tình trạng |
|---|---|---|
| 1 | [#635](https://github.com/thomasMinh1995/firstframe-ai/issues/635) | [#640](https://github.com/thomasMinh1995/firstframe-ai/pull/640) · [20be633e5](https://github.com/thomasMinh1995/firstframe-ai/pull/640/commits/20be633e5f5cd29ad9a78b8cda2d564bcfcf5838) · 368 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/640/checks) · [squash ee005dbed](https://github.com/thomasMinh1995/firstframe-ai/commit/ee005dbed00cc8aa96ef02a7f0b9f8ac87fb63df) |
| 2 | [#636](https://github.com/thomasMinh1995/firstframe-ai/issues/636) | [#641](https://github.com/thomasMinh1995/firstframe-ai/pull/641) · [199899fdf](https://github.com/thomasMinh1995/firstframe-ai/pull/641/commits/199899fdf52c1db2896235ed536aba3ff8dd05bc) · 469 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/641/checks) · [squash 3a775adde](https://github.com/thomasMinh1995/firstframe-ai/commit/3a775adde18cfeaadc4781749f965802856c26f4) |
| 3 | [#637](https://github.com/thomasMinh1995/firstframe-ai/issues/637) | [#642](https://github.com/thomasMinh1995/firstframe-ai/pull/642) · [58213bba1](https://github.com/thomasMinh1995/firstframe-ai/pull/642/commits/58213bba1d999704d2be511f805b69afee40ffe2) · 488 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/642/checks) · [squash 0eb20d93a](https://github.com/thomasMinh1995/firstframe-ai/commit/0eb20d93acd556c7b80c5b2d905d4d97b02d0422) |
| 4 | [#638](https://github.com/thomasMinh1995/firstframe-ai/issues/638) | [#643](https://github.com/thomasMinh1995/firstframe-ai/pull/643) · [a90fc89f4](https://github.com/thomasMinh1995/firstframe-ai/pull/643/commits/a90fc89f45581d3eac273077f4c1257ea3875c1f) · 488 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/643/checks) · [squash 53e42fe2f](https://github.com/thomasMinh1995/firstframe-ai/commit/53e42fe2f6f5c886173145ecf4685c13f265cec0) |
| 5 | [#639](https://github.com/thomasMinh1995/firstframe-ai/issues/639) | [#645](https://github.com/thomasMinh1995/firstframe-ai/pull/645) · [1bf418ea3](https://github.com/thomasMinh1995/firstframe-ai/pull/645/commits/1bf418ea3879ff70481a179c0381fb8e3ea68f71) · 427 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/645/checks) · [squash a94727911](https://github.com/thomasMinh1995/firstframe-ai/commit/a9472791172923ee8581898dac3f6653e3257c2f) |
| 6 | [#669](https://github.com/thomasMinh1995/firstframe-ai/issues/669) | [#675](https://github.com/thomasMinh1995/firstframe-ai/pull/675) · [7d1ee6aaf](https://github.com/thomasMinh1995/firstframe-ai/pull/675/commits/7d1ee6aaf1adbf109837ab25ed633d6a3c96e54d) · 464 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/675/checks) · [squash 4bfce1dff](https://github.com/thomasMinh1995/firstframe-ai/commit/4bfce1dffa9ccdb51cf9221e448292ee4e97a179) |
| 7 | [#670](https://github.com/thomasMinh1995/firstframe-ai/issues/670) | [#676](https://github.com/thomasMinh1995/firstframe-ai/pull/676) · [977f26c3d](https://github.com/thomasMinh1995/firstframe-ai/pull/676/commits/977f26c3d797286352acdd6e14ead7c6f87a5873) · 451 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/676/checks) · [squash 1aed3ee34](https://github.com/thomasMinh1995/firstframe-ai/commit/1aed3ee3414e29777fde1e5bd43b8c5803b0195d) |
| 8 | [#671](https://github.com/thomasMinh1995/firstframe-ai/issues/671) | [#677](https://github.com/thomasMinh1995/firstframe-ai/pull/677) · [696abd82e](https://github.com/thomasMinh1995/firstframe-ai/pull/677/commits/696abd82eb3bd23d8a39be5b73b5fa4805a17bdb) · 475 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/677/checks) · [squash 8442327d3](https://github.com/thomasMinh1995/firstframe-ai/commit/8442327d3bbe24c11b29050d88323c0e4ceaa68c) |
| 9 | [#672](https://github.com/thomasMinh1995/firstframe-ai/issues/672) | [#678](https://github.com/thomasMinh1995/firstframe-ai/pull/678) · [71a377bdc](https://github.com/thomasMinh1995/firstframe-ai/pull/678/commits/71a377bdc345abdbb4a99dd49812372b8737df70) · 449 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/678/checks) · [squash 5fef5f6e4](https://github.com/thomasMinh1995/firstframe-ai/commit/5fef5f6e4e44c72619dd16d7fe1f39aec3d5f827) |
| 10 | [#673](https://github.com/thomasMinh1995/firstframe-ai/issues/673) | [#682](https://github.com/thomasMinh1995/firstframe-ai/pull/682) · [5c57945dd](https://github.com/thomasMinh1995/firstframe-ai/pull/682/commits/5c57945ddf6d390392fc8d303ab305e0919f896d) · 485 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/682/checks) · [squash d7bc8426b](https://github.com/thomasMinh1995/firstframe-ai/commit/d7bc8426bcdc5462059bba4f9b2ff4a1968443ef) |
| 11 | [#674](https://github.com/thomasMinh1995/firstframe-ai/issues/674) | [#690](https://github.com/thomasMinh1995/firstframe-ai/pull/690) · [1a5fec011](https://github.com/thomasMinh1995/firstframe-ai/pull/690/commits/1a5fec011179fc5a3cd19d30eeda6973472de17b) · 499 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/690/checks) · [squash cca162f1a](https://github.com/thomasMinh1995/firstframe-ai/commit/cca162f1aa9076141d5874810c982bf1304f4df9) |
| 12 | [#705](https://github.com/thomasMinh1995/firstframe-ai/issues/705) | [#712](https://github.com/thomasMinh1995/firstframe-ai/pull/712) · [8b6584007](https://github.com/thomasMinh1995/firstframe-ai/pull/712/commits/8b6584007997313d4464bab0c0f22552c74c8b42) · 463 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/712/checks) · [squash 9296ae536](https://github.com/thomasMinh1995/firstframe-ai/commit/9296ae53660d47430a46baacb0ab4a7aad546d27) |
| 13 | [#706](https://github.com/thomasMinh1995/firstframe-ai/issues/706) | [#720](https://github.com/thomasMinh1995/firstframe-ai/pull/720) · [79edbcc10](https://github.com/thomasMinh1995/firstframe-ai/pull/720/commits/79edbcc1017b7c694b99cc44db48fede7fa84160) · 468 dòng · [4/4 CI](https://github.com/thomasMinh1995/firstframe-ai/pull/720/checks) · [squash 16e3af650](https://github.com/thomasMinh1995/firstframe-ai/commit/16e3af6506e7633b169539e138e8053849c086cb) |
| 14 | [#707](https://github.com/thomasMinh1995/firstframe-ai/issues/707) | Theo [phạm vi PR 14](pr-14-body.md) trên `16e3af650` |

Nền PR 12–17 `34721c46418da4b83fe1ddd438438eb33f496f0e`. Giữ nguyên B0 và bộ kín K. V2 tắt mặc định, chỉ thử với hồ sơ Qwen cục bộ và dữ liệu tổng hợp. Bản khung ba mốc là ứng viên cho đối chứng ở PR 18.

Nền PR 6–11 `53be3b41f93853ec478e27fd8ddac4fed8bc549e` sau #651–653 và #662–665. Kế thừa kiểm thứ tự và mốc cắt hiện có. Mỗi PR giữ V1, khóa nguồn ở V2 và chạy test trên dữ liệu tạm.

B0 ngày 20/12 đủ 96 lượt V1. Hai model đều 0/32 hồi quy L + H theo chấm sơ bộ bằng AI. K vẫn kín. Ở 11 lượt 7B cần sửa thoại, mọi cảnh đều có schema cấm thoại. [PR 11](pr-11-body.md) kiểm `format` gửi qua Ollama với HTTP giả. V2 chỉ cấm thoại khi có lệnh im lặng áp dụng cho cảnh đó. V1 giữ hành vi cũ.

Khóa trước B0 với hai tác nhân AI độc lập soạn và kiểm chéo 4 cặp K. Dữ liệu và phiếu tách ngoài Git. Mã SHA-256 đầu vào `8ad03319e4c8db73bb3826938a321f72783454331700c1a81a1e131bd1d8b6e8`, phiếu `74f30924610998fd084ecc93b67e8559ffa5b0e08539539bc497be7c72bacecb`, lịch chạy và ngân sách B0 `8bdedc192ccb5678ae8fc184b945bb12511f2b188894c2ff9cec5e661ff3224a`.

Với PR 6–20, đối chiếu issue khi triển khai. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) liên quan diễn biến và thời lượng, [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) liên quan nguồn góp ý, [#630](https://github.com/thomasMinh1995/firstframe-ai/issues/630) xử lý Vertex và chẩn đoán chung, [#470](https://github.com/thomasMinh1995/firstframe-ai/issues/470) tập trung giảm lượt rà cảnh Gemini. Kiểm diff đã vào dev để tránh làm trùng. Không đóng các issue đó chỉ vì có phần dùng chung.

## 3. Các mốc chuyển bước

| Mốc | Chủ trì dự kiến | Điều kiện chuyển tiếp |
|---|---|---|
| Sau PR 5 | Người phụ trách đo và người giữ đề | Công cụ phân biệt đúng hai model, đã khóa đề và cách chấm trước khi chạy. Có B0 mới cho cả hai với cùng V1, 48 lượt mỗi model. Chỉ xem phần phát triển được phép |
| Sau PR 11 | Backend | Truy lại nguồn đúng, kiểm cả hai đường. Tái hiện và chặn lỗi đã rõ, không tăng gửi ẩn, không khóa sửa tay. Có ma trận sai lọt, đúng bị chặn và trường hợp chưa rõ |
| Sau PR 17 | Backend và giao diện | Xem lại được bản nguồn, thông báo đúng phần, không mất nội dung. Thao tác cũ, thẻ, bản ngắn, bản đủ và nhiều khối vẫn đọc được |
| Sau PR 18 | Người phụ trách đo | Có kết quả đối chứng và quyết định giữ hay bỏ từng thay đổi tùy chọn cho từng model. Chưa xem dữ liệu K. Phần không có lợi ích vẫn giữ đường tương thích |
| Sau PR 19 | QA và người phụ trách đo | Qua G1, kiểm 16/16 tổ hợp, 32 cặp backend, API cũ/mới, PDF và quay lui. Khóa đúng SHA squash, tham số, schema và phiên bản từng cấu hình |
| PR 20 | Người giữ đề, người đọc và người tổng hợp | Từng model có G2 và xác nhận độc lập trên cùng bản. Phân xử và chốt điểm trước khi lộ tên model. Ghi quyết định dù trượt cả hai |

**Mốc ưu tiên nếu cần chia nhỏ đợt triển khai.** Hoàn tất PR 1–5 để có nền so sánh. Tiếp đến PR 6–11 ngăn lan truyền sai và PR 12–17 cải thiện ngay phần sinh. PR 14 có thể đi sớm sau PR 5 khi đường góp ý ổn định. PR 7 và 8 có thể chuẩn bị độc lập nhưng dùng chung tệp, nên nhập lần lượt và kiểm lại trên nền mới. Không bắt đầu chạy đối chứng chỉ vì từng PR đã xanh nếu các đường cần đo chưa tích hợp.

## 4. G2 và ngân sách đề xuất

Đo hai cấu hình `qwen2.5:3b` và `qwen2.5:7b` riêng. Giữ ngưỡng [G2 gốc](../bilingual-workflow/giai-doan-2.md). Một hành trình cần đủ bước, đúng tiếng và giữ ý. Bắt buộc ≥7/8 **từng hướng**, ≥3/4 giữ kín và ≥3/4 mỗi đường trong hướng đó, L1 đạt cả hai hướng đích Anh và không lọt lỗi nghiêm trọng. Ghi cả trường hợp chưa đủ căn cứ. Không bù chéo model, hướng hay đợt.

- **Điểm chính** dùng 4 đề L và 4 đề mới K chưa lộ × 4 hướng. **Hồi quy lịch sử** dùng 4 L và 4 H cũ × 4 hướng. Công thức và vai trò từng bảng nằm trong [giao thức đo](danh-gia-g2.md). L được sinh một lần trong cùng cấu hình và đợt, đọc chung cho hai bảng. Không dùng H đã đọc để tuyên bố còn giữ kín.
- **Dự toán** gồm 2 model × 3 đợt × 48 lượt riêng = **288 hành trình**, tối đa 9.216 lần gửi. Tối đa 512 lần gọi đối chứng ngoài G2. Trần mới **9.728 lần gửi cục bộ**, không tự dùng API ngoài. Trước đợt chính, ước lượng lại giờ máy và giờ đọc từ B0. Ghi cả chi phí lượt hỏng và độ trễ p50, p95.
- **Quyết định** chỉ đề xuất thử rộng hơn cho cấu hình vượt cả G2 và xác nhận, không có hồi quy nghiêm trọng. Nếu cả hai trượt, giữ AI thử nghiệm tắt, xác định bước đầu làm sai và quay lại PR chịu trách nhiệm. Nếu cả hai đạt, so chất lượng, chặn nhầm, thời gian và chi phí trên lượt đạt. Không tự đổi mặc định hay phát hành.

**Chi phí tham khảo.** Với tốc độ hai đợt 3B cũ, một khối 48 lượt mất khoảng 85–99 phút máy. Chưa có mốc tương đương cho 7B. Nếu chấm hai người độc lập, dự trù 576 phiếu hành trình và thời gian phân xử. Xem [giao thức](danh-gia-g2.md) để phân biệt phần điểm chính, hồi quy và đối chứng.

## 5. Quy tắc thực hiện từng PR khi được giao triển khai

1. Xác minh `origin/dev`, tạo worktree cách ly từ SHA đã kiểm, giữ thay đổi dở. Không đọc, sao chép hoặc liên kết tệp môi trường của repo. Dùng `PYTHON_DOTENV_DISABLED=1`, `FIRSTFRAME_ENV=local`, `AUTH_MODE=local`, SQLite mới và `DATASET_DIR` tạm. Kiểm đích thật của `get_project_store`. Với test dùng fixture hoặc thay store sang đường tạm. Không dùng dữ liệu dự án thật.
2. Tạo test mới trên nền trước khi sửa. Chạy đúng lệnh trong mẫu, ghi SHA và lỗi đúng nguyên nhân, sửa và chạy lại cùng kỳ vọng. Hỏng dependency hoặc fixture không phải RED. Nếu nền đã xanh, ghi đúng kết quả và xác định phần thiếu. PR tài liệu ghi RED/GREEN hành vi N/A và kiểm nội dung, liên kết. Chỉ dùng provider giả trong CI. Không tuyên bố đã chạy các lệnh dưới đây ở lượt lập kế hoạch.
3. Ở `backend/` chạy lệnh riêng của PR và `python -m pytest -q`. Ở `frontend/` cài theo lockfile và chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` theo [CI](../../../.github/workflows/checks.yml). Từ gốc chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Mỗi PR tối đa **499 dòng thêm + xóa** gồm code, test, tài liệu, lockfile và tệp sinh.
4. Với giao diện và luồng kịch bản, dùng [fixture local](../../../backend/tests/ui_workspace_fixture.py) và [hướng dẫn hai lựa chọn](../../setup/bilingual-writing.md). Chạy `node tests/ui-language.browser.cjs`, `node tests/writing-language.browser.cjs`, `pnpm test:browser:screenplay-mobile` và bài liên quan. Dựng lại với bộ chọn tắt, chạy `node tests/ui-language.browser.cjs --disabled`. Ghi kiểm desktop, 320 px, 390 px, bàn phím, focus, tương phản và thao tác khi phản hồi đến muộn.
5. Khi nhập kế hoạch vào Git, PR 1 chỉ gồm bốn tài liệu cốt lõi cùng mẫu số 1. Giữ tên tệp ở dạng chữ với mẫu chưa nhập Git, bổ sung liên kết tại PR tương ứng. Mỗi PR tiếp theo mang theo mẫu riêng. Nếu dự toán thực vượt trần, tách trước khi mở và bổ sung mẫu riêng, giữ đủ test.
6. Điền mẫu bằng bằng chứng thật. Mở nháp vào `dev` khi được giao, so số dòng trên GitHub, tự review toàn diff, xử lý nhận xét và xác nhận review theo ruleset cùng tất cả CI áp dụng trên đúng SHA. Khi đổi base/head phải kiểm lại. Nếu được giao merge, chỉ squash vào `dev` và xác minh SHA squash trước phần phụ thuộc. Lưu URL, bằng chứng kiểm và trạng thái vào kế hoạch. Không tự mở PR hay thực thi chiến dịch từ tài liệu này.
