# Chuẩn bị nghiệm thu P0 · 29/12/2026

**Chưa chạy staging. Giữ mở #725, #356 và #353.** Chưa đủ dữ liệu đề xuất phát hành. Đây là kết quả ngoại tuyến trên [dev 19274263](https://github.com/thomasMinh1995/firstframe-ai/commit/192742637c2026ab5f3e0a814ae3b19a865b60f6) sau [Import 7/13](https://github.com/thomasMinh1995/firstframe-ai/pull/881). SHA staging chưa xác minh. Không gửi yêu cầu AI, không dùng quota, không đổi billing hay dữ liệu staging.

[Kế hoạch P0](plan.md) · [Kiểm trước đó](offline-p0.md) · [Biên bản 28/12](staging.md) · [Critic](../ground-critic-in-story-cards/plan.md) · [Import](../import-screenplay/plan.md)

## Phần đã kiểm

| Phạm vi | Kết quả | Giới hạn |
|---|---|---|
| Backend | `python -m pytest -q -n 4 --dist=worksteal --tb=short` trên checkout sạch, SQLite tạm, tắt dotenv và chặn kết nối ra ngoài. `27ebf859` đạt 11.216, `19274263` đạt 11.221. Mỗi lượt bỏ qua 1, có 7 cảnh báo. | Bài so sánh hợp đồng cũ chỉ chạy tại `e5198db`. Cảnh báo tuần tự hóa Pydantic cần phân biệt với lỗi khi sinh thật. |
| Hồi quy và giao diện | Trên `27ebf859`, 3.014 bài trọng tâm và 403 bài liên quan #801–803 đạt, có trùng nhau. Frontend qua typecheck, lint, 56 bộ test, build và 62/62 ca trình duyệt 320/390 px. | #881 thêm lưu trữ Import, test và tài liệu. Frontend không đổi giữa hai SHA. Chưa tính các sửa đổi chưa commit ở máy hoặc PR 8. |
| Đầu vào | 4 brief công khai và 2 ca hồi quy riêng A/B khớp dấu băm. 6/6 lưu và đọc lại đúng qua API cục bộ. 6/6 qua bước chuẩn bị của bộ chạy thử, cùng 16 tệp prompt. | Dừng trước sinh. Không mở hai mẫu độc lập #367. Không dùng đáp án A/B để chỉnh luật hay prompt. |

## Bằng chứng cũ và phần còn thiếu

### #725 · Từ dàn cảnh đến Writer

Giữ 12/12 mẫu đúng, loại 32/32 mẫu sai của #704. Phát lại riêng `outline_cut_problem` trên cảnh đã lưu. Hai SHA cho cùng kết quả. Các nhãn chưa xác minh đứng riêng dù hàm có báo lỗi hay không.

| Bộ | Số cảnh phân biệt | Đúng bị chặn | Sai lọt theo nhãn cũ | Chưa xác minh |
|---|---:|---:|---:|---:|
| Lượt 25 | 29 | 6 | 1 | 7 |
| Lượt 26 | 28 | 5 | 1 | 0 |
| #813 | 13 | 2 | 1 | 0 |
| #827 | 13 | 2 | 0 | 2 |
| #852 | 13 | 1 | 1 | 0 |
| Sau #854 | 13 | 0 | 1 | 3 |

- Ca 02 cảnh 2 sau #854 thiếu cử chỉ giữ vạt áo theo v1. Khi sinh mới v1.1 cho phép tự chọn. Nếu bản duyệt đã có hành động, Writer phải giữ đúng người và thời điểm. Chấm riêng hai phiên bản.
- Ca 05 sau #854 còn cả ba cảnh chưa xác minh. Cảnh 1 không có cảnh báo cục bộ, cảnh 2 và 3 bị chặn. Phải xác định bằng chứng trước khi giao Writer. Không suy ra cảnh 1 đã đạt.
- Writer lưu ở lượt 25 và 26 qua kiểm thứ tự lần lượt 7/8 và 5/6 cảnh. Ca 03 thiếu hành động ở cảnh 1 rồi cảnh 2 trên hai lượt khác nhau. Lô 28/12 chỉ có 2/2 cảnh Writer của ca 01 qua phép kiểm này.
- Trên lô mới, kiểm #801 khi nghĩa chưa rõ, #802 khi ghép lại cảnh đúng, #803 khi sửa đúng chỗ tối đa một lần. Đối chiếu ID, người thực hiện, thứ tự, điểm nối, điểm dừng và lời gốc trên bản áp dụng, Writer và PDF. Nếu còn lỗi bắt buộc tái hiện được trước lô, hoãn lô chung để xử lý.

### #356 · Góp ý đúng nguồn

Phát lại phản hồi Qwen đã lưu. BK-07 chính và xác nhận đều đạt 7/7 nhãn và 7/7 nội dung. Nhóm mở rộng đúng nội dung 4/4, đúng nhãn 3/4. Ca `gate-question` trả `uncertain` trong khi kỳ vọng `aligned`. Giữ bất đồng này riêng. Khôi phục trích dẫn 6/6 bằng mô phỏng sau #869 chưa đo được Gemini chọn thẻ đúng.

Trong lô mới, ghi số nhận xét quan sát được trên số dự kiến. Kiểm từng nhận xét theo ID và phiên bản thẻ, nghĩa, nhãn, nội dung người dùng thực sự thấy. Đối chiếu lựa chọn tác giả. Không gọi lại Critic để chọn kết quả tốt hơn. PDF đạt vẫn có thể kèm góp ý lỗi.

### #353 · Sáu dự án mới

Lô 28/12 trên `ff3da33e` ghép được 20/20 lần gửi với trace đã lưu, gồm 15 HTTP 200, 4 lỗi 503 và 1 lỗi 429. Không cộng kết quả cũ vào lô mới. Dùng bảng dưới cho mỗi SHA riêng. Dấu — là chưa đo.

| Ca | Điểm dừng hoặc lỗi cũ | Lô mới | #725 dàn cảnh / Writer | #356 nguồn / nghĩa / nhãn / hiển thị | #353 PDF / mốc / điểm dừng | Giây / thoại lặp | Trace / lần gửi |
|---|---|---|---|---|---|---|---|
| 01 | PDF 18/18 khối, Critic thiếu dẫn chứng hợp lệ | Chưa chạy | — | — | — | — | — |
| 02 | Planning dừng vì 503 | Chưa chạy | — | — | — | — | — |
| 03 | Cảnh 2 qua kiểm cục bộ sau tự sửa, duyệt nghĩa gặp 429 | Chưa chạy | — | — | — | — | — |
| 04 | Chưa gửi | Chưa chạy | — | — | — | — | — |
| 05 | Chưa gửi | Chưa chạy | — | — | — | — | — |
| 06 | Chưa gửi | Chưa chạy | — | — | — | — | — |

## Điều kiện trước lần gửi đầu tiên

- [ ] Người giao việc đã nhận báo cáo và đồng ý chạy staging. Xác nhận bản triển khai, SHA runtime, image, trạng thái dịch vụ và nơi lưu hồ sơ riêng. Nếu Import làm thay đổi SHA ứng viên, kiểm diff và chạy lại phần bị ảnh hưởng cùng 6 ca chuẩn bị trên SHA mới. Không tự deploy.
- [ ] Khóa lại bộ chạy theo bản triển khai. Bộ ngày 28/12 còn cố định `ff3da33e` và chính sách cảnh 28. Ở `19274263` chính sách là 30, dấu băm `gemini_plan_review` đã đổi dù 16 tệp prompt giữ nguyên. Chỉ bản sao ngoại tuyến được điều chỉnh. Phép đối chiếu cục bộ nhận cấu hình chuẩn, từ chối 10/10 biến thể sai. Kiểm lại mã, prompt, schema, tham số sinh, model và giới hạn bằng dữ liệu đọc từ runtime. Không bỏ điều kiện kiểm.
- [ ] Xác minh đúng đích Langfuse, lọc dữ liệu riêng, thư mục bằng chứng mới, DB QA cách ly và đường thu trace lỗi. Giữ nguyên bản thảo hiện hữu. Chỉ gửi các trường brief được phép.
- [ ] Gemini Developer `gemini-3.5-flash-lite`, billing tắt, còn ít nhất 96 lượt miễn phí và không trùng lịch dùng quota. Trần 16 lượt mỗi ca gồm thử lại, 180 giây mỗi yêu cầu. Dự kiến 150–300 nghìn token, 20–35 phút chưa gồm chấm. Hạn mức, chi phí và độ trễ thực chưa xác minh.

**Trong lô** — Một dự án mới mỗi brief, không góp ý tay. Kiểm quota còn đủ cho các ca còn lại và hồ sơ sau từng ca. Tách một lần tự sửa dàn cảnh khỏi tối đa một lần nối tiếp an toàn mỗi ca do lỗi tạm thời. Dừng nếu kết quả gửi chưa rõ, có nguy cơ trùng, lỗi lặp, sai nguồn, thiếu quota, mất trace hoặc đổi SHA. Giữ hồ sơ dở dang, không chạy bù hay gộp SHA. Xác minh lại cấu hình sau lô.

**Chấm và bàn giao** — Đối chiếu [v1](../../evaluations/screenplay-quality-rubric-v1/README.md) và [v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) riêng trên cùng đầu ra. Cần 6/6 liền mạch theo v1, 58/58 mốc và 13/13 điểm dừng, riêng A/B 5/5 ở từng tầng dàn cảnh áp dụng, Writer và PDF. Cả 6 PDF mở được, đúng phiên bản, nội dung và thứ tự khối. Mỗi phim 120–180 giây sau lọc, không lặp thoại. Tách ước tính khỏi đọc diễn có bấm giờ. Chấm riêng chuyển biến, nhịp, thoại và câu kết, ghi người chấm và dẫn chứng.

Ghép 100% lần gửi với trace kể cả lỗi và thử lại. Ghi token vào/ra, thời gian, chi phí và đơn vị nếu có. Mỗi nhóm báo đủ sáu ca theo đạt, trượt, bị chặn, chưa chạy. Hiện cả ba P0 đều chưa chạy 6/6 trên staging ở mốc này. Kiểm Import A1–A9 riêng. Chỉ bắt đầu Screenplay Version Comparison sau khi cả hai nhóm có bằng chứng nghiệm thu.
