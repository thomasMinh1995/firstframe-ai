# Hai tấm vé · Kiểm hành động và tự sửa cảnh trong nháp

Ngày 22/12/2026 · Hai lỗi P0 · Đang triển khai theo thứ tự bên dưới. Kết quả kiểm được ghi trong phiếu từng PR.

- [#679](https://github.com/thomasMinh1995/firstframe-ai/issues/679) xử lý các cách diễn đạt tương đương trước khi kết luận cảnh sai.
- [#680](https://github.com/thomasMinh1995/firstframe-ai/issues/680) cho Writer sửa đúng cảnh bị từ chối một lần khi có căn cứ.
- Nền lập kế hoạch là [`dev` tại 8442327d3bbe24c11b29050d88323c0e4ceaa68c](https://github.com/thomasMinh1995/firstframe-ai/commit/8442327d3bbe24c11b29050d88323c0e4ceaa68c), xác minh trực tiếp trên GitHub. Lượt thử trước đó chạy trên [staging 1aed3ee sau #676](https://github.com/thomasMinh1995/firstframe-ai/commit/1aed3ee3414e29777fde1e5bd43b8c5803b0195d). Hai phiên bản khác nhau.
- Theo dõi phạm vi chung với [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) và [#674](https://github.com/thomasMinh1995/firstframe-ai/issues/674). Rà lại đường viết có kiểm nguồn sau khi cập nhật nền. Không đóng hai issue này. Đếm thẻ đề cương, thời lượng, UI và nâng cấp model nằm ngoài hai P0.

## Bằng chứng và ca hồi quy

Giữ đề gốc gồm hai cảnh, 90 giây, chỉ Mai và bố. Mai đặt tiền lẻ mua hai vé ở quầy. Trong khán phòng trống, ghế cạnh Mai vẫn gập. Bố bước vào, bấm hai tấm vé rồi ngồi xuống bên con khi màn ảnh sáng lên.

Với Flash-Lite và Flash MINIMAL, ba kết quả tự động của cảnh 2 bị từ chối. Lần có lời nhắc chép câu cuối qua được nhưng chỉ còn 27 từ. Lần bị ngắt ban đầu do giới hạn riêng của công cụ thử khi dàn cảnh tự sửa không tính là lỗi Writer. Đã phát lại ngoại tuyến bốn văn bản tại `sequence_problem` với hai mô-đun kiểm thứ tự trùng nội dung trên nền lập kế hoạch. Đây là chẩn đoán trước triển khai, chưa phải kết quả chạy toàn bộ suite ở SHA mới.

| Ca | Bằng chứng cần đưa vào fixture | Kết quả hiện tại | Tiêu chí |
| --- | --- | --- | --- |
| A | Bố cầm hai vé, “bấm một lỗ tròn nhỏ trên mỗi tấm vé”, ngồi xuống, luồng sáng rọi lên màn ảnh. | Nhận bước vào và ngồi, bỏ sót bấm vé. | Nhận một hành động đủ hai vé và kiểm ánh sáng ở đúng mốc. Giữ chi tiết âm thanh. |
| B | Bố bấm từng tờ, ngồi xuống. “Đúng lúc đó, luồng sáng mạnh mẽ từ phía sau phóng thẳng lên màn ảnh rộng phía trước, thắp sáng cả khán phòng.” | Báo thiếu mốc sáng. | Cho qua khi có căn cứ cùng thời điểm và đúng màn ảnh. Từ chối nếu chỉ bật đèn phòng. |
| C | Bố cầm hai vé, bấm một tấm rồi tiếp tục bấm tấm thứ hai. Ánh sáng máy chiếu soi gương mặt. | Báo sai số lượng. | Nhận hai vé. Bản chỉ sáng trên mặt vẫn cần kiểm riêng mốc màn ảnh. Thêm biến thể đủ mốc để chứng minh thứ tự và số lượng đúng. |
| D | Bản trùng nguyên văn câu cuối. | Qua kiểm tra. | Tiếp tục hợp lệ. Không lấy việc sao chép làm điều kiện qua kiểm tra. |

Rút gọn dữ liệu thử, không đưa nhật ký, mã người dùng hay phản hồi dịch vụ nguyên gói vào repo. Đổi nhân vật, vật và bối cảnh để kiểm khả năng áp dụng chung. Kiểm cả một lần bấm bị thiếu, lặp lại tấm thứ nhất, tấm thứ ba, đổi người, phủ định, chỉ nhắc dụng cụ, thoại, đưa hành động sang cảnh 1 và mốc sáng sai thời điểm. Với câu thoại đã khóa, vẫn bắt buộc nguyên văn.

## Thứ tự triển khai

Tất cả PR loại `fix`, base `dev`. Sau mỗi PR, đợi squash rồi cập nhật và ghi lại SHA nền thực tế trước PR phụ thuộc. Kiểm thay đổi chồng lấn với các PR về nguồn tác giả. Dự toán gồm cả code, test và tài liệu được đưa vào PR. Mỗi PR tối đa 499 dòng thêm và xóa, tách tiếp và bổ sung mẫu nếu vượt.

Khi đưa tài liệu vào từng PR, PR 1 mang plan và mẫu 1, mỗi PR sau mang mẫu của mình. Dự toán bên dưới tính phần tài liệu đó. Lưu sẵn cả bốn mẫu trong thư mục kế hoạch trước khi triển khai.

| PR | Issue | Nhánh | Phụ thuộc | Dự toán thêm + xóa |
| --- | --- | --- | --- | --- |
| [1](pr-1-body.md) | #679 | `fix/recognize-distributed-scene-actions` | Độc lập | 300 + 45 = 345 |
| [2](pr-2-body.md) | #679 | `fix/verify-equivalent-scene-cues` | PR 1 | 315 + 45 = 360 |
| [3](pr-3-body.md) | #680 | `fix/classify-writer-sequence-failures` | PR 2 | 305 + 35 = 340 |
| [4](pr-4-body.md) | #680 | `fix/recover-rejected-draft-scene-once` | PR 3 | 370 + 50 = 420 |

### PR 1 · Nhận hành động trên từng vật và đếm theo ngữ cảnh

Tách bằng chứng người, động từ, vật và số đếm trong `author_sequence.py` và `scene_sequence.py`. Ghép các phần của cùng một thao tác khi có tập vật đã xác định và các phần không trùng nhau. Chặn việc suy số lượng từ âm thanh, danh từ chỉ dụng cụ hoặc câu kể. Đặt lại ngữ cảnh khi đổi người, vật hay cảnh.

- Đỏ dự kiến — Ca A mất hành động bấm vé. Ca C bị báo sai số lượng ngay cả khi có đủ hai vé và mốc sáng rõ.
- Xanh cần đạt — A và biến thể C đủ mốc qua kiểm tra. Một vé, sai chủ thể, làm lại, sai địa điểm hay câu phủ định vẫn bị chặn. Ca mở hộp và các mẫu cũ giữ kết quả.

```sh
PYTHON_DOTENV_DISABLED=1 python -B -m pytest -q tests/test_distributed_scene_actions.py tests/test_author_action_sequence.py tests/test_outline_action_sequence.py tests/test_performed_action_order.py
```

### PR 2 · Kiểm mốc sáng và thứ tự trên toàn cảnh

Kiểm quan hệ thời gian giữa hành động cuối và mốc nhìn thấy trong `scene_sequence.py`. Đối chiếu cả `outline_cut_problem`, `_scene_order_error` và `validate_preview` trên toàn cảnh sau khi ghép khối. Kiểm cả tạo nháp, viết thử và chọn phiên bản. Ghi lại chính xác lỗi còn lại khi chỉ đủ một phần bằng chứng.

- Đỏ dự kiến — Ca B vẫn báo thiếu mốc dù có ánh sáng lên màn ảnh đúng lúc bố ngồi. Tách riêng biến thể chỉ sáng trên mặt để kiểm đối chứng.
- Xanh cần đạt — B và các biến thể đủ căn cứ đi tiếp, giữ nguyên câu chữ và nhịp diễn tới PDF. Cảnh sai mốc, đảo thứ tự hoặc chỉ sáng ở hành lang bị chặn. Ca C gốc được đánh giá độc lập về mốc kết.

```sh
PYTHON_DOTENV_DISABLED=1 python -B -m pytest -q tests/test_equivalent_scene_cues.py tests/test_outline_action_sequence.py tests/test_writer_action_sequence.py tests/test_screenplay_selection.py tests/test_screenplay_pdf.py
```

### PR 3 · Phân loại lỗi và chuẩn bị yêu cầu sửa có giới hạn

Tạo kiểu lỗi nội bộ tương thích `MalformedProviderResponseError` từ kết quả kiểm sau khi nhận phản hồi trong `screenplay_writing.py`. Giữ thông báo công khai. Dựng yêu cầu sửa thuần dữ liệu với mã lỗi, đoạn nguồn, cảnh đích và bản bị từ chối. Tách dữ liệu AI khỏi hướng dẫn. Kiểm giới hạn trước gửi, kể cả khi rút gọn ngữ cảnh. Không phân loại bằng cách dò chuỗi thông báo.

- Đỏ dự kiến — Kết quả Writer đúng schema nhưng sai hành động chỉ trả lỗi chung. Không có lý do có cấu trúc gắn với cảnh để tạo yêu cầu sửa.
- Xanh cần đạt — Chỉ lỗi hành động đủ căn cứ có mã và dữ liệu cần thiết. Yêu cầu sửa có khóa riêng, giữ ràng buộc gốc và vừa ngân sách. Luồng hiện hành chưa phát sinh lượt gọi mới.

```sh
PYTHON_DOTENV_DISABLED=1 python -B -m pytest -q tests/test_writer_repair_contract.py tests/test_screenplay_writing.py tests/test_screenplay_context.py tests/test_bilingual_screenplay_writer.py tests/test_writer_action_sequence.py
```

### PR 4 · Tự sửa một lần trong nháp và khôi phục an toàn

Trong `draft_workflow.py`, bắt riêng lỗi PR 3 tại vòng viết cảnh. Dùng lại `RecordedProvider`, cơ chế hủy, giới hạn và checkpoint hiện có. Kiểm toàn bộ phản hồi sửa như lần đầu. Chỉ ghi bản đạt vào nháp. Đối chiếu bản lưu, phiên bản chọn và PDF. Giữ nguyên API viết thử, sửa khối, xử lý lỗi mạng và luồng chấp nhận bản nháp.

- Đỏ dự kiến — Provider giả trả cảnh sai rồi đúng nhưng nháp dừng ở 1/2. Tiếp tục cùng yêu cầu chỉ phát lại bản sai.
- Xanh cần đạt — Nháp tự sửa đúng cảnh, duyệt 2/2 và xuất đúng bản. Sau hai kết quả sai, nháp dừng có kiểm soát. Không tạo thêm lượt khi tiếp tục, khởi động lại hoặc gặp trạng thái chưa rõ.

```sh
PYTHON_DOTENV_DISABLED=1 python -B -m pytest -q tests/test_draft_writer_repair.py tests/test_draft_runs.py tests/test_draft_progress.py tests/test_provider_checkpoint_recovery.py tests/test_draft_unavailable.py tests/test_staging_gemini.py tests/test_screenplay_pdf.py
```

## Hợp đồng tự sửa và khôi phục cho #680

1. Phạm vi chỉ gồm lệnh tạo nháp tự động. Phải có kết quả Writer đã ghi nhận, hợp lệ về cấu trúc, sai một điều kiện hành động có thể mô tả. Lỗi dàn cảnh đầu vào phải dừng trước Writer. Không thêm lần gửi cho thao tác tác giả tự viết hoặc sửa.
2. Bám đúng phiên bản nguồn và cảnh. Hướng dẫn chỉ ra phần cần sửa và yêu cầu giữ phần còn đúng. Không đưa lý do nội bộ, văn bản AI hay nguồn thô vào log vận hành. Kiểm quyền sở hữu lượt chạy, trạng thái hủy, nguồn và giới hạn trước khi gửi và trước khi nhận kết quả.
3. Khóa lần sửa phải ổn định khi phát lại, phân biệt với lần đầu và gắn với đúng cảnh, phiên bản nguồn, yêu cầu ban đầu và kết quả đã nhận. Không dùng thời điểm hay UUID mới làm khóa. Tái dùng đường lưu yêu cầu và phản hồi sẵn có. Nháp cũ thiếu căn cứ hoặc khác cấu hình phải dừng an toàn.
4. Mỗi cảnh trong cùng lượt và cùng nguồn có tối đa một lần sửa. Tính vào ngân sách chung và giới hạn token hiện hữu. Không tự tăng quota, hạ kiểm tra, thay provider hay đổi billing, IAM và cấu hình staging.

| Tình huống thử bằng provider giả | Số lượt Writer cho cảnh đích | Kết quả |
| --- | --- | --- |
| Đúng ngay, gồm A và B đã sửa bộ kiểm | 1 | Giữ văn bản, sang bước tiếp. |
| Sai thật rồi đúng | 2 | Cảnh 1 giữ nguyên. Duyệt hai cảnh, nhận nháp, chọn bản, đọc lại và đối chiếu PDF. |
| Lần sửa vẫn sai | 2 | Giữ phần đã lưu, không đưa bản sai vào kịch bản, tiếp tục cùng nguồn không phát sinh lần ba. |
| Hủy, đổi nguồn, hết ngân sách sau lần đầu, hoặc yêu cầu sửa quá dài | 1 | Không gửi sửa. Nếu hủy trong khi sửa, không áp kết quả muộn. |
| Timeout, 429, 503, thiếu phản hồi, sai schema, chặn an toàn | 1 lần gửi ban đầu, 0 lần tự sửa | Giữ chính sách hiện có cho lỗi dịch vụ và thao tác tiếp tục rõ ràng của người dùng. |
| Ngắt sau ghi kết quả đầu, sau gửi sửa hoặc sau ghi kết quả sửa | Tối đa 2, không gửi trùng | Phát lại kết quả đã biết. Nếu không rõ lần gửi có kết quả hay chưa, dừng. Kiểm cả hai thao tác tiếp tục đồng thời. |

## Cách kiểm và bàn giao

- Khi được giao triển khai, dùng checkout sạch, kiểm không có tệp dotenv có thể tự nạp. Tắt tự nạp, trỏ DB tới SQLite mới và dữ liệu thử tới thư mục tạm riêng. Xác minh đích trước khi chạy. Dùng fixture `drafting`, provider giả và kiểm tra số yêu cầu theo cảnh. Không gọi AI thật hoặc tự triển khai staging để chạy test.
- Mỗi lệnh PR chạy từ `backend/`. Tệp test đầu tiên là tệp mới dự kiến. Thêm test trước khi sửa, chứng minh đỏ đúng nguyên nhân trên SHA nền rồi chạy lại nguyên kỳ vọng. Nếu đã xanh, đối chiếu khác biệt nền trước khi tiếp tục. Chạy cả `PYTHON_DOTENV_DISABLED=1 python -B -m pytest -q` sau sửa.
- Từ `frontend/` chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, sau đó `pnpm test:browser:screenplay-mobile` trên fixture QA ở 320 và 390 px. Không sửa giao diện trong kế hoạch này.
- Từ gốc repo chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Đối chiếu số dòng với GitHub và ghi kết quả vào từng mẫu PR. Chỉ PR cuối mỗi issue dùng từ khóa đóng. Không gộp thay đổi đang dở ngoài phạm vi.
- Nếu có hồi quy, hoàn tác PR gây lỗi theo thứ tự ngược phụ thuộc. Ưu tiên ngừng tự sửa khi có nguy cơ gửi trùng. Giữ nguyên các bản đã lưu và lịch sử, không phát lại lượt có kết quả chưa rõ.

## Trạng thái tích hợp

- PR 1 · [#681](https://github.com/thomasMinh1995/firstframe-ai/pull/681) · bốn job CI đạt trên `a623c1e088e7517516070da82287b94de0bd6cce` · squash vào `dev` tại [`3549973`](https://github.com/thomasMinh1995/firstframe-ai/commit/3549973dfb9a6adcf6a65bfe312749d12458258b).
- PR 2 · [#683](https://github.com/thomasMinh1995/firstframe-ai/pull/683) · bốn job CI đạt trên `2c03465672723fdf315b39b6e1cbbfd9ac48ef54` · squash vào `dev` tại [`39af149`](https://github.com/thomasMinh1995/firstframe-ai/commit/39af1495185b941336d2d0557008ace22bea29d7).
- PR 3 · [#684](https://github.com/thomasMinh1995/firstframe-ai/pull/684) · bốn job CI đạt trên `2262745a96d36e4b2c23c2737c0d84533560f4ea` · squash vào `dev` tại [`d8ca791`](https://github.com/thomasMinh1995/firstframe-ai/commit/d8ca791cd1a932d70e3b8c6b17357df3e93b4cd0).
