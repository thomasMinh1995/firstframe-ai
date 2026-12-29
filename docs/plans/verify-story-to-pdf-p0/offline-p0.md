# Kiểm ngoại tuyến #353 và #725 · 29/12/2026

[Phạm vi, lệnh kiểm và điều kiện staging](plan.md) · [Báo cáo cũ](staging.md) · [Phát lại cũ](replay.md)

**Giữ mở cả hai issue.** Đã đối chiếu `dev` từ `bbd4a870` tới `ffd03d1e`. Cây mã của PR #871 ở `61cbe707` giống commit squash `ffd03d1e`. Dùng bản sau squash làm nền, không lấy số QA của SHA cũ làm kết quả sinh mới. Trong phần việc này không gửi yêu cầu AI, không truy cập staging, không thay billing.

## #353 · Đối soát lô ngày 28/12

Kiểm SHA runtime đã lưu `ff3da33e`, manifest 4+2 và 6 dấu băm đầu vào của brief v1 theo [hướng dẫn v1.1](../../../demo/evaluations/family-short-film-golden-v1-1/README.md). Đối chiếu đa tập các lần gửi theo công đoạn, dấu băm đầu vào, prompt, schema, trạng thái HTTP và token vào/ra với bản đọc trace lưu riêng. Giữ số lần xuất hiện nếu có nhiều lần gửi trùng đầu vào. Bỏ riêng sự kiện phát lại planning của ca 03 vì không có lần gửi mới.

| Ca | Đã ghép | Kết luận |
|---|---:|---|
| 01 | 10/10 | SHA tệp PDF khớp biên nhận 2 trang và 18/18 khối. Góp ý lỗi dẫn chứng thuộc #356. |
| 02 | 3/3 | Lần reasoning đầu lỗi 503, nối lại thành công. Planning dừng vì 503. |
| 03 | 7/7 | Lần kiểm cục bộ ban đầu chặn cảnh 2 vì thiếu hành động. Dàn cảnh sau tự sửa qua phần kiểm xác định. Duyệt nghĩa gặp 429, chưa xác nhận bản này đủ điều kiện giao Writer. |
| 04–06 | Chưa gửi | Không có kết quả sinh để chấm. |

Đủ 20/20 lần gửi với 15 phản hồi thành công, 4 lỗi 503 và 1 lỗi 429. Tổng trên phản hồi có số liệu là 44.845 token vào và 6.235 token ra. Chi phí tiền tệ chưa xác minh. Không mở hai ca kiểm độc lập #367.

## #725 · Phạm vi thay đổi và kết quả

Khi brief yêu cầu trao đổi bằng lời, phần kiểm trước đây nhận nhầm động từ trong lời đề nghị là thời điểm bắt đầu chuyển vật. Nếu đề nghị được kể gián tiếp, câu đáp chỉ có gật đầu còn lọt qua. Nay xét nhịp thực hiện sau đề nghị, yêu cầu lời xác nhận khi chỉ có cử chỉ trước động tác. Giữ trường hợp Writer còn chỗ viết đối thoại, câu gật đầu có lời đi kèm và cử chỉ khi không bắt buộc nói. Không thêm lời thay tác giả.

Từ backend cách ly chạy `python -m pytest -q tests/test_indirect_coordination.py 'tests/test_author_action_sequence.py::test_incompatible_planning_checkpoint_remains_readable_without_any_new_call[29]'`. Trên nền #871, 8/14 trượt gồm 7 ca phối hợp và checkpoint cũ. Khi tự kiểm, thêm hai phản ví dụ về hành động thật cùng câu với đề nghị. Cuối cùng 16/16 đạt. Chính sách cảnh 30 giữ bản nháp 29 đọc được, từ chối nối sai phiên bản trước khi gọi model.

Kiểm `outline_cut_problem` riêng từng cảnh trên cùng bản đề xuất đã lưu hoặc bản cuối bị chặn có nhãn. Mỗi bộ dưới đây có 13 cảnh. Số liệu là trước → sau. Nhãn chưa xác minh giữ riêng dù hàm có chặn hay không.

| Bộ | Đúng bị chặn | Sai lọt | Chưa xác minh |
|---|---:|---:|---:|
| #813 | 2 → 2 | 1 → 1 | 0 |
| #827 | 2 → 2 | 0 → 0 | 2 |
| #852 | 1 → 1 | 1 → 1 | 0 |
| Sau #854 | 0 → 0 | 3 → 1 | 3 |

- Ca 04 sau #854 đã chặn đúng cảnh 2. Ca 02 vẫn bị tính sai theo v1 vì thiếu cử chỉ giữ vạt áo. [v1.1](../../../demo/evaluations/family-short-film-golden-v1-1/README.md) cho phép tự chọn khi sinh mới. Mốc bắt buộc của cảnh 2 theo [phiếu từ brief](../../evaluations/screenplay-quality-rubric-v1-1/working_set.json) là xỏ chỉ, khâu, đặt áo rồi hỏi. Không đổi nhãn cũ.
- Ca 03 sau #854 đã bị chặn ở cảnh 1 vì từ nhấc chuyển thẳng sang đặt, thiếu nhịp nhận ra hai vật. Trường hợp này thuộc bộ khác với ca 03 của lô 28/12.
- Bộ #704 giữ 12/12 đúng và loại 32/32 sai. Lượt 25–26 mỗi lượt có 18 bản dàn cảnh thô và kiểm điểm dừng, tương ứng 40 lần xét cảnh. Gộp cùng mã ca, vị trí và nội dung cảnh thành 29 và 28 mẫu. Lượt 25 có 6 chặn nhầm, 1 lọt, 7 chưa rõ. Lượt 26 có 5 chặn nhầm, 1 lọt, 0 chưa rõ. Không đổi tổng trước và sau.
- Trên Writer lưu từ lượt 25, 26 và ngày 28/12, kiểm 8, 6 và 2 cảnh gắn đúng ID nguồn. Phần phối hợp không chặn thêm. Kiểm thứ tự bằng `_scene_order_error` chặn thêm cảnh 1 ca 03 lượt 25 vì đã đặt vật xuống trước khi nhìn. Vẫn chặn cảnh 2 ca 03 lượt 26. Hai cảnh ngày 28/12 đều qua. Chưa kết luận chất lượng cho các bản thiếu hoặc bị chặn.

### Đối chứng bổ sung trên #872

Chạy `python -m pytest -q tests/test_scene_prerequisites.py` cùng kỳ vọng trên nền `ffd03d1e` và bản sửa. Từ 25 trượt, 8 đạt thành 33/33 đạt. Dùng nhân vật và vật khác với bộ chấm. Không lấy lời thoại làm hành động.

| Nguồn | Đối chứng | Kết quả |
|---|---|---|
| Ca 02 sau #854 | Giữ nguyên bản từ brief, mẹ tự khâu | Qua dàn cảnh và Writer. Tách riêng sai khác v1/v1.1. |
| Biến thể ca 02 | Thêm vào bản duyệt hành động giữ vạt trong lúc khâu | Writer nhận khi giữ nguyên, chặn khi bỏ hoặc đổi người. Mục đích sau động tác không xóa phần việc đồng thời. |
| Ca 03 sau #854 | Bản lưu và biến thể khôi phục nhịp nhìn giữa lần nhấc và lần đặt đầu tiên | Bản lưu bị chặn cả trước và sau khi giao Writer. Bản thêm đủ hai trạng thái qua cả hai bước. Bỏ nhịp nhìn ở Writer bị chặn. |
| Ca 03 ngày 28/12 | Cử chỉ đưa tay liền trước động tác nhấc | Giữ kết quả cũ ở cả dàn cảnh đầu và bản tự sửa. |

Phạm vi xác định gồm câu nêu rõ ai giữ bộ phận nào và cảnh một người có nhịp nhìn thấy hai vật cùng loại sau khi nhấc hoặc mở. Khi cách nói khác khiến quan hệ đồng thời hoặc hai trạng thái chưa rõ, chuyển các trường hợp mơ hồ đã kiểm về `UNCERTAIN`. Cần #801 cho đánh giá nghĩa rộng hơn. Ba cảnh chưa xác minh sau #854 vẫn giữ riêng.

Đây là các phép kiểm trực tiếp trên dữ liệu đã lưu. Chưa phát lại trọn pipeline với cùng prompt và schema, chưa chấm lại toàn bộ PDF hay đọc diễn. Không dùng kết quả này thay cho sáu dự án mới. Chờ báo người giao việc trước khi chạy staging và chỉ chạy khi đủ quyền, đủ 96 lượt miễn phí và đã kiểm billing tắt.
