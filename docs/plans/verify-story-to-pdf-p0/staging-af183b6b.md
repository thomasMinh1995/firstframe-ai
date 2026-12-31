# Nghiệm thu P0 · 29/12/2026 · af183b6b

[Điều kiện nghiệm thu](readiness-19274263.md) · [Mã ứng viên](https://github.com/thomasMinh1995/firstframe-ai/commit/af183b6b5098666e59595c7fab522c6ca1187c51) · [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52462353072) · [Nghiệm thu Import](../import-screenplay/acceptance.md)

**Giữ mở #353, #356 và #725. Chưa đủ điều kiện phát hành.** Một lô 4+2 trên cùng bản triển khai, Gemini Developer `gemini-3.5-flash-lite`, billing tắt. Không chạy bù dữ liệu 28/12.

## Kiểm trước lô

- Import 13/13 đã merge qua #887, #874 đã đóng. Các phép kiểm nhập kịch bản A1–A9 có biên bản riêng trên localhost. Không bật cờ Import trên staging.
- Trên checkout sạch `af183b6b`, backend 11.230 đạt, 1 bỏ qua hợp đồng lịch sử, 7 cảnh báo. Frontend qua typecheck, lint, 57 bộ test và build. Lượt mobile đầu thiếu URL API lúc build nên đã dừng. Build lại với cấu hình CI rồi chạy đủ 62/62 ca đạt ở 320 và 390 px.
- Khớp 6/6 đầu vào, lưu và đọc lại trên SQLite tạm. Bộ chạy ngoại tuyến xác nhận 6/6, chính sách cảnh 30, 16 prompt và cùng cấu hình workflow như bản chuẩn bị. Không gửi yêu cầu model. Không mở hai mẫu độc lập #367.
- 13:16 giờ Việt Nam, Google Cloud xác nhận billing tắt. Bộ đếm chia sẻ ghi 492/500 lượt ngày và hai lỗi vượt hạn mức. Tối đa 8 lượt theo số ghi nhận, thiếu dự phòng 96 lượt. Chưa gửi brief. [Hạn mức ngày của Gemini](https://aistudio.google.com/docs/rate-limits) đặt lại lúc 00:00 giờ Thái Bình Dương, tức 15:00 giờ Việt Nam ngày 29/12. Phải đọc lại trước khi chạy.
- Giai đoạn triển khai ban đầu vẫn phục vụ `ce8a525c`. Bộ kiểm từ chối sử dụng image này cho lô `af183b6b`.
- 13:24, GitHub Checks, Screenplay mobile và Staging đã thành công. Backend healthy, nhãn image và SHA runtime trùng `af183b6b`, image ID bắt đầu `sha256:f11209472ae`. Đối chiếu mã ứng dụng khớp, không chèn bản vá. Đúng dự án Langfuse staging, SQLite tạm, cấu hình model đúng, 180 giây/yêu cầu, trần 16 lượt/ca. Bước này không gửi yêu cầu sinh.
- 15:00, Cloud Monitoring trả 429 khi đọc số liệu. Đây là lỗi đọc giám sát, tách khỏi các lần gửi Gemini. Kiểm tra lại lúc 15:01 xác nhận cùng SHA, image, cấu hình và Langfuse. Lúc 15:03, sau tác vụ Writer khác, dự án ghi nhận 9/500 lượt ngày, đủ 96 lượt dự phòng. Billing tắt. Chạy TestClient trong container riêng của image staging, không mở cổng, dùng SQLite tạm. Không chỉnh brief, không góp ý tay.

## Kết quả lô 15:03–15:13 giờ Việt Nam

**Dừng trước ca 06 do lỗi 503 lặp lại.** Ca 03 gặp 503 ở góp ý kịch bản. Ca 05 gặp 503 ở Critic Story Plan, nối lại đúng lượt một lần sau 65 giây và nhận được phản hồi. Không chọn bản tốt nhất, không chạy bù. Hai lần dừng tại dàn cảnh là quyết định kiểm nội dung, tách khỏi lỗi hạ tầng.

| Ca | Trạng thái cuối | HTTP 200 / 503 | Langfuse | Token vào / ra | Chờ model (giây) | Khối PDF | Mốc PDF v1 / v1.1 | Giây ước tính |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 01 | Có PDF | 9 / 0 | 9/9 | 22.704 / 3.310 | 22,6 | 20/20 | 9/9 · 9/9 | 146 |
| 02 | Có PDF sau một lần tự sửa dàn cảnh | 10 / 0 | 10/10 | 27.184 / 4.078 | 38,8 | 19/19 | 8/9 · 9/9 | 140 |
| 03 | Có PDF, góp ý kịch bản chưa hoàn tất | 8 / 1 | 9/9 | 20.951 / 2.694 | 19,9 | 13/13 | 8/9 · 8/9 | 121 |
| 04 | Dàn cảnh bị chặn sau khi tự sửa | 5 / 0 | 5/5 | 20.177 / 5.079 | 19,8 | — | — | — |
| 05 | Dàn cảnh bị chặn sau khi tự sửa | 5 / 1 | 6/6 | 20.843 / 2.950 | 15,5 | — | — | — |
| 06 | Chưa gửi | 0 / 0 | — | — | — | — | — | — |

Đối chiếu 39/39 lần gửi, gồm 37 lần HTTP 200 và 2 lần HTTP 503. Khớp 5/5 trace brief riêng và 47/47 mốc kiểm nguồn còn lại. Tổng 111.859 token vào và 18.111 token ra trên phản hồi có số liệu, 129.970 token. Tổng thời gian chờ provider 116,5 giây, trung vị HTTP 200 là 2,716 giây. Không tính thời gian chờ nối, SSH hay chấm. Không có chứng từ chi phí tiền tệ riêng.

15:13–15:14, kiểm lại sau lô xác nhận backend healthy, cùng SHA, image, mã ứng dụng, cấu hình model và dự án Langfuse. Billing tắt trước và sau từng ca. Hệ thống ghi nhận 48/500 lượt của cả dự án sau lô. Số lượt QA lấy từ biên nhận, không suy từ chênh lệch bộ đếm.

### #353 · Đối chiếu theo tiêu chí

| Tiêu chí | Đạt | Trượt | Bị chặn hoặc chưa đủ dữ liệu | Chưa chạy |
|---|---:|---:|---:|---:|
| PDF khớp đúng bản Writer | 3 | 0 | 2 | 1 |
| Liền mạch v1 trọn luồng | 1 | 2 | 2 | 1 |
| Liền mạch v1.1 trọn luồng | 1 | 1 | 3 | 1 |
| 120–180 giây ước tính, không lặp thoại | 3 | 0 | 2 | 1 |
| Góp ý Story Plan có trong bản lưu và kết xuất được | 4 | 0 | 1 | 1 |

- [V1](../../evaluations/screenplay-quality-rubric-v1/README.md) ở Story Plan đạt 44 mốc, trượt 2, chưa xác minh 12 trên 58. Tại từng tầng dàn cảnh áp dụng, Writer và PDF đạt **25/58**, trượt 2, chưa xác minh 31. Điểm dừng đạt **6/13**, chưa xác minh 7. Riêng A/B chưa xác minh được mốc nào trong 5 điểm dừng ở ba tầng này. Bản bị chặn không được tính vào dàn cảnh áp dụng.
- [V1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) trên cùng đầu ra đạt 26 mốc cuối, trượt 1, chưa xác minh 31. Tách kiểm phạm vi, 6/6 cảnh có PDF đạt. Ca 02 chưa rõ trạng thái cuối ở Story Plan. Giữ nguyên điểm v1.
- 3 PDF mở được, 52/52 khối khớp nội dung và thứ tự, 12 câu thoại không lặp hoặc trùng nguyên câu trong hành động. Thời lượng tính theo `performed_seconds` và 190 tiếng thoại/phút sau lọc. Chưa có lượt diễn đọc bấm giờ.

**Chất lượng do Codex chấm qua văn bản** — Ca 01 có chuyển biến rõ từ tự xoay xở sang phối hợp (cảnh 1 khối 8, cảnh 2 khối 7–9). Lời ở cảnh 2 khối 6 giải thích lại việc đang thấy. Ca 02 kết tốt bằng câu hỏi ở cảnh 2 khối 12, nhưng khối 3 đề nghị lấy kim chỉ sau khi mẹ đã cầm ở khối 2. Ca 03 cho thấy hai người chăm sóc lẫn nhau ở cảnh 2 khối 2–4, nhịp cuối bị hụt ở khối 7–9. Chưa có bản cuối cho ba ca còn lại.

## Phát hiện trên bản gốc

**#725 · Ca 03, cảnh 2** — Thiếu nhịp đặt bát trước khi buông. Story Plan phần giữa nói đưa một phần về phía mẹ. Phần kết chỉ mô tả bát ở trạng thái đã đặt. Dàn cảnh áp dụng giữ khoảng trống này, bước kiểm nghĩa trả về không có lỗi. Writer và PDF cảnh 2 khối 7–9 vẫn chuyển từ đưa sang buông. Chấm trượt `2/action-3` ở cả v1 và v1.1. Điểm dừng được chấm riêng.

Phát lại ngoại tuyến cùng nguồn và ID cảnh trên SHA nghiệm thu, không sửa đầu ra đã chấm. Cả `outline_cut_problem` và `_scene_order_error` đều cho qua bản gốc. Thay riêng “đưa một phần về phía mẹ” bằng “đưa bát canh về phía mẹ” khiến cả hai phát hiện `missing_action`. Giữ cách diễn đạt ban đầu và thêm hành động đặt bát xuống trước mẹ thì cả hai cho qua. Có 221 kiểm thử hiện hữu đạt trong `test_motion_at_cut.py` và `test_action_observations.py`. Cần bổ sung phản ví dụ dùng cách gọi thay cho vật sau hành động chia phần. Không khóa theo tên phim.

**#725 · Ca 02** — Cảnh 1 đã tự sửa một lần. Cảnh 2 giữ nguyên ID và nội dung. Thiếu hành động Huy giữ vạt áo khi mẹ khâu theo v1. V1.1 cho phép khi sinh mới từ brief này. Ở Story Plan, sau khi đặt áo xuống bàn lại có dòng cầm áo. Trạng thái cuối chưa rõ. Dàn cảnh áp dụng, Writer và PDF giữ áo trên bàn.

**#725 · Ca 04 và 05** — Ca 04 bị chặn lần đầu dù đã có lời đề nghị, câu đáp, lời đếm và cùng nâng. Chuẩn hóa đồng thời câu đếm và cụm “cùng dùng lực nâng” trong bản sao làm mất cảnh báo phối hợp nhưng còn cảnh báo điểm dừng. Bản tự sửa thật giữ nguyên cảnh 1, cảnh 2 bị lỗi ký tự. Ca 05 bị chặn hai lần ở cảnh 2. Sau sửa đã có diễn đạt thao tác bằng mục đích, chưa thể hiện chắc chắn trạng thái đã bắt đầu. Giữ riêng để kiểm lại, chưa kết luận chặn nhầm.

**#356 · Phân biệt nguồn với ý nghĩa** — Có 5 phản hồi Critic sau 6 lần gửi, gồm lần nối ca 05. Kiểm 26/26 ID trích dẫn thuộc tập thẻ cho phép và nằm trong danh sách thẻ đã dẫn. Bốn kết quả đã lưu khớp phiên bản ứng viên và trích dẫn. Dùng đoạn hiển thị thật của `DraftRunPanel` trên cùng SHA để kết xuất cục bộ 7 thông báo từ 4 bản lưu. Phép kiểm này chưa bao gồm thao tác của tác giả trên trình duyệt staging.

- Ca 01 dẫn đúng thẻ kết nhưng gắn `mismatch` vì không viết lại yêu cầu cắt và vị trí va-li. Phần mở đã xác nhận vị trí, kế hoạch kết ở câu hỏi, không có câu đáp hay di chuyển va-li. Đánh giá sai khi xét toàn bản.
- Ca 02 nhận ra chi tiết cầm áo sau khi đặt. Dẫn lý do sai về thứ tự xỏ chỉ, khâu cúc và để lộ mã thẻ, mã ràng buộc trong lời góp ý.
- Ca 03 khuyến nghị bỏ cử chỉ mẹ giữ vành bát. Cử chỉ diễn ra trước điểm cắt và brief không cấm. Chưa đủ căn cứ kết luận mâu thuẫn. Lỗi 503 sau đó thuộc bước góp ý **kịch bản**, tách riêng khỏi góp ý **Story Plan**. Ca đã kết thúc, không thể nối, PDF và trace đầy đủ. Sau khi xác minh đã giữ lỗi, không gửi lại ca này và chỉ tiếp tục các ca còn nguyên.
- Ca 04 bị chặn đúng trước công bố. Phát lại xác nhận `invalid_quote` vì model kết luận sai xưng hô trên thẻ chưa có lời thoại. Ca 05 có nhận xét `aligned` phù hợp ý chính sau khi dịch vụ phục hồi. Ca 06 chưa chạy.

## Thứ tự xử lý

1. #725 · Tái hiện bằng fixture độc lập cho việc chuyển vật sau khi chia phần và đếm trước khi nâng. Giữ nguyên cảnh đúng, giới hạn một lần tự sửa. Không lấy ca kín làm luật.
2. #356 · Kiểm nhận xét dựa trên toàn bản, lỗi xưng hô khi chưa có lời thoại và mã nội bộ trong góp ý. Giữ chặn nhận xét thiếu căn cứ.
3. #353 · Sau khi xử lý hai nhóm trên, kiểm lại điều kiện và quyền cho một lô mới trên cùng SHA. Không ghép ca 06 hoặc cộng các đợt. Chưa bắt đầu Screenplay Version Comparison.
