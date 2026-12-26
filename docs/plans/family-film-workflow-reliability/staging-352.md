# #352 · Chiếc khóa kéo trên staging · 15/12/2026

Báo cáo bên dưới là mốc trước khi sửa. [Đọc kết quả sau bốn PR Phase 2.6](phase-26-352.md).

**Chưa đạt.** Hai lần chạy riêng đều dừng trước Writer. Không có bản chọn hay PDF để chấm 9 mốc, 2 điểm dừng và thời lượng diễn. Không quy đổi dữ liệu thiếu thành điểm 0. Giữ báo cáo nháp và giữ #385 nháp.

## Cách thực hiện

1. Kiểm [deploy](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49489504424), frontend và backend cùng chạy `f3d2fbc7f905387ad6b4ba1686e4006e0901cd27`. Dùng phiên Google thường có sẵn, không kiểm lại lượt đăng nhập từ đầu.
2. Tạo hai dự án riêng từ [brief công khai v1](../../../demo/evaluations/family-short-film-golden-v1/cases.json). Giữ năm ràng buộc, chọn tiếng Việt, để trống trường thời lượng. Chỉ ở dự án thứ hai, đổi cả hai cụm thời lượng thành 301 giây.
3. Kiểm không có nháp đang chạy. Bật tạm Gemini 3.5 Flash-Lite trên staging trong cửa sổ bảo trì giới hạn 10 phút, không gắn billing. Chọn tạo nháp tự động một lần mỗi dự án. Không thêm câu trả lời, sửa tay hay gửi lại khi lỗi.
4. Sau khi dừng, khôi phục backend về AI tắt. Xác nhận lại SHA, Google Auth, Langfuse và billing. Đọc dữ liệu đã lưu ở chế độ chỉ đọc, ghép trace theo dự án và lượt chạy. Kiểm môi trường, SHA, thời lượng, băm phản hồi đã phân tích và sự hiện diện của các bản trung gian. Giữ dữ liệu chi tiết ngoài Git.

| Giờ Việt Nam | Mục tiêu | Lệnh gọi / sự kiện | Bản có bằng chứng khớp Langfuse | Kết quả |
|---|---|---|---|---|
| 14 giờ 53 phút 40 giây | 120–180 giây, đích 150 | 5 / 16 | [Brief và Story Plan](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3Bb0c593eb0863bdbfefecdc0abc602110) | Hai ứng viên, một lần tự sửa, cả hai bị chặn |
| 14 giờ 55 phút 26 giây | 301 giây | 2 / 5 | [Brief](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3Bb93a5e0007f9cc8fe513c536d2491051) | Làm rõ đã lưu, Gemini HTTP 503 tại planning |

Sáu phản hồi thành công khớp băm trên trace. Lượt 301 giây chưa tới dàn cảnh. Không suy ra tác động của thời lượng khi hai lượt không đi đến cùng bước.

## Lần lệch đầu tiên ở bản 2–3 phút

- **Story Plan thô.** Mục ảnh cuối thêm va-li đã kéo kín dù brief chỉ yêu cầu khóa qua chỗ mắc. Phần kết đã lưu loại chi tiết đó, dừng khi ông Phúc hỏi “Mấy giờ con đi?”. Mở và thân đã lưu giữ hai lượt kéo, ba gỡ vải, chà nến rồi hai cha con kéo thử. Ghi chú vẫn yêu cầu hai cảnh.
- **Critic là cảnh báo đầu tiên.** JSON đọc được nhưng chỉ 3/6 dẫn chứng hợp lệ. `idea` ghép ba đoạn, `constraint-1` và `constraint-2` ghép qua câu bị bỏ. [Bộ kiểm nguồn](../../../backend/app/application/revision_review.py) từ chối đúng. Nhận xét còn dùng từ “Cha” trong lời kể để kết luận sai xưng hô. Không xuất bản góp ý này. Luồng vẫn chạy.
- **Dàn cảnh là bước chặn.** Cả hai ứng viên giữ nguyên cảnh một. Câu 3 có “Mai dùng tay phải kéo thanh trượt”, câu 5 có “Mai kéo mạnh thanh trượt thêm một lần nữa”. Câu 6 dừng tay. [Bộ đếm](../../../backend/app/application/scene_evidence.py) bỏ lượt đầu. Với cùng hành động, thay “dùng tay phải” bằng “dùng tay” thì đếm đủ hai. Đổi sang tay trái vẫn chỉ đếm một. Đây là đối chứng ngoại tuyến, không sửa dữ liệu staging.
- **Điểm nối và câu cuối.** Ông Phúc bước tới ở phần chuyển và lại bước tới đầu cảnh hai. Ở ứng viên đầu, [hàm ghép câu cuối](../../../backend/app/application/scene_suggestions.py) giữ “Ông Phúc hỏi Mai.” rồi thêm một lời dẫn hỏi nữa. Chỉ có một câu thoại. Yêu cầu tự sửa giữ nguyên cảnh hai nên lời dẫn trùng vẫn còn. Giao diện báo đã lưu dàn cảnh nhưng danh sách được duyệt có 0 cảnh.
- Phát lại Critic và hai yêu cầu dàn cảnh trên đúng phiên bản. Đầu vào, prompt và schema của cả ba đều khớp mã băm Langfuse. Phát lại tái hiện cảnh báo dẫn chứng, giữ cảnh 2 và lỗi lặp ở cảnh 1. Không có lần gọi Writer, chọn bản hoặc xuất PDF.

## Đọc 9 mốc v1 ở mức ứng viên

| Mốc | Điều thấy trong dàn cảnh | Đánh giá sơ bộ |
|---|---|---|
| 1 · Vào | Mai một mình ở lối vào buổi tối | Chưa chỉ rõ va-li phía trong ngưỡng cửa |
| 1 · Kéo lần đầu | Mai dùng tay phải kéo, khóa mắc mép vải | Có, bộ đếm bỏ sót |
| 1 · Kéo lần hai | Mai kéo thêm, khóa vẫn không nhích | Có |
| 1 · Dừng | Mai buông tay và dừng | Hành động đạt, phần chuyển cần kiểm riêng |
| 2 · Vào | Ông Phúc đến gần | Lặp bước đến ở phần chuyển, cần xác nhận điểm nối |
| 2 · Gỡ | Ông Phúc gỡ vải | Có |
| 2 · Chà | Ông Phúc chà nến sau khi gỡ | Có |
| 2 · Thử | Mai giữ thân va-li, ông Phúc kéo qua chỗ mắc | Phân vai phù hợp ví dụ v1, cần làm rõ Mai giữ trong lúc thử |
| 2 · Dừng | Ứng dụng ghép đúng câu hỏi và người nói | Lặp lời dẫn, chưa có bản duyệt để xác nhận trạng thái cuối |

## Điều kiện kiểm lại

1. Kiểm cả tay trái và tay phải, phủ định, sai người, một hoặc ba lần kéo. Chỉ tính động tác đã thực hiện. Kiểm việc chuyển cảnh và lời dẫn trước khi đánh dấu một cảnh cần giữ.
2. Với Critic, yêu cầu trích liên tục trong cùng đoạn, phân biệt lời kể với lời nhân vật. Không nới kiểm dẫn chứng. Kiểm lại các phản hồi đã lưu trước khi tiêu hao quota mới.
3. Khi dịch vụ đáp ứng, tạo lượt mới không góp ý, yêu cầu đủ 9/9 và 2/2 trên Writer. Đối chiếu bản đã chọn với PDF, dấu tiếng Việt, thứ tự, mã băm và thời lượng diễn. Giữ riêng các ca lỗi dịch vụ và các lần phát lại.
