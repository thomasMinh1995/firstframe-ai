# Bước 13 · Sáu phim gia đình trên staging

**Chưa đạt #353.** Sáu dự án đã chạy trên cùng bản [56ea7992](https://github.com/thomasMinh1995/firstframe-ai/commit/56ea79928edb503fd8f02701725c88719b6ac27f).
Hai trace ghi nhận xuất PDF. Chỉ một tệp kiểm được đến từng khối. Cả A và B dừng ở dàn cảnh.
Giữ [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) nháp. Chưa đủ căn cứ đề xuất phát hành.

## Phạm vi và cách đọc

- [Plan](../plans/verify-six-family-films-on-staging/plan.md) · [Triển khai và HTTPS](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52076337554) · [Phiếu v1](screenplay-quality-rubric-v1/README.md) · [Đối chiếu v1.1](screenplay-quality-rubric-v1-1/README.md).
- Ngày 27/12/2026, từ 08:03:03 đến 08:38:43 UTC theo các trace nháp. Sau #845, #848 đổi Story Plan và nâng policy lên 18 trước khi sinh. Đã chốt lại nền gồm #846 và #848. Không thể quy thay đổi kết quả riêng cho #846.
- Xác minh SHA, ảnh backend, mã chạy và Langfuse trước và sau. Dùng phiên bản cách ly của đúng ảnh đang chạy, không chèn mã ứng dụng. Mỗi dự án dùng SQLite tạm. Gọi các API qua TestClient trong ảnh, không đo trình duyệt hay đăng nhập.
- Hai checksum của [tập v1](../../demo/evaluations/family-short-film-golden-v1/manifest.json) khớp. Bốn ca công khai và hai ca A/B đã dùng trong phát triển. Tập độc lập của #367 vẫn niêm phong. Không dùng phiên bản dài của #409.
- Chỉ truyền tiêu đề, ý tưởng, ràng buộc và ngôn ngữ. Sinh mới Story Plan và dàn cảnh. Không góp ý tay, không bù ca. Tách lần tự sửa nội dung khỏi lần thử lại lỗi dịch vụ trên cùng nháp.
- Cùng 16 tệp prompt. Gemini Developer `gemini-3.5-flash-lite` ở mọi bước, 180 giây mỗi yêu cầu, tối đa 16 yêu cầu mỗi nháp và 4.096 token đầu ra mỗi lần.

## 1. Kỹ thuật

| Ca | Kết quả | Lần trả 503 | Yêu cầu | Quan sát nháp | Giây | Token vào | Token ra |
|---|---|---|---:|---:|---:|---:|---:|
| 01 · Chiếc khóa kéo | Chặn trước Writer | Sinh dàn cảnh | 6 | 20 | 89,46 | 21.340 | 3.884 |
| 02 · Chiếc cúc áo | Có sự kiện PDF, thiếu tệp | Viết cảnh 2 | 11 | 37 | 109,06 | 25.946 | 3.375 |
| 03 · Bát canh để phần | PDF 1 trang khớp 12/12 khối | Không | 10 | 31 | 43,72 | 25.776 | 3.306 |
| 04 · Chậu húng qua ngưỡng cửa | Gián đoạn khi sinh dàn cảnh | Sinh dàn cảnh | 5 | 12 | 94,01 | 15.744 | 5.847 |
| 05 · A | Chặn trước Writer | Không | 5 | 15 | 22,78 | 20.678 | 2.724 |
| 06 · B | Chặn trước Writer | Không | 5 | 15 | 19,70 | 20.298 | 2.802 |
| **Tổng** | **1 PDF đã mở và đối chiếu** | **3** | **42** | **130** | | **129.782** | **21.938** |

Ba lần 503 ở lượt gửi số 4 của ca 01, số 8 của ca 02 và số 4 của ca 04. Mỗi lần tiếp tục một lần từ đúng nháp.
Thời gian tính từ lúc bắt đầu đến khi kết thúc quan sát cuối của từng trace nháp, gồm chờ thử lại trong nháp. Không cộng gián đoạn giữa các ca.
Các phản hồi 503 thiếu số token. Tổng 151.720 token là phần có số đo.
Billing Gemini tắt trước và sau. Hạn mức miễn phí từ 0 lên 42 lượt đã dùng trên 500, còn 458 lúc đối soát. Không có số đo chi phí USD từng yêu cầu.

### Bằng chứng và giới hạn

- Có sáu trace brief và sáu trace nháp. Tổng 42 lượt gọi trong Langfuse khớp bộ đếm dịch vụ với 39 HTTP 200 và 3 HTTP 503. Không có 429. Trong 42 lượt có 30 khớp cả nhật ký riêng và trace theo đầu vào, prompt, schema và phản hồi hoặc lỗi tương ứng.
- Ca 02 mất kết nối SSH. Khi kiểm lại, không còn gói tạm trên VM. Khôi phục 11 quan sát gọi model theo SHA, thời gian và hai mã băm brief. Trong đó có 10 lần thành công và 1 lỗi 503. Chưa có nhật ký phía gửi để đối chiếu riêng 11 lần này.
- Trace 02 xác nhận dàn cảnh lần hai được áp dụng trước Writer. Cảnh 1 được lưu một lần, cảnh 2 gặp 503 rồi tiếp tục. Mã băm bản chọn và danh sách hình ở sự kiện PDF khớp sự kiện chọn. Thiếu văn bản và tệp để kiểm từng khối. Không chấm nội dung từ mã băm, không gửi lại ca.
- Ca 04 khớp đầy đủ 4/5 lượt. Lần 5 khớp ba mã băm yêu cầu. Gemini trả HTTP 200 với `MAX_TOKENS`, JSON dở dang. Trace ghi lỗi và thiếu mã băm phản hồi cùng số token của lần này. Dùng số token do Gemini trả. Luồng dừng với `unknown_result`.
- Sau đối soát, bốn gói 03–06 còn trên VM đã được kiểm checksum và dọn. Hai gói 01–02 không còn khi kiểm. Hồ sơ 01 đã về đủ. Mã định danh, dữ liệu thô và phiếu có trích dẫn nằm ngoài Git.

## 2. Liền mạch theo metric v1

Mỗi tầng có 58 mốc gồm trạng thái vào cảnh, hành động theo thứ tự và điểm dừng. Bảng giữ cả ca chưa có đầu ra. Chỉ chấm dàn cảnh chính thức khi có bản tương ứng. Bản bị loại dùng để tìm nguyên nhân.

| Tầng | Đạt | Trượt | Chưa xác minh | Điểm dừng đạt trên 13 | Điểm dừng A/B đạt trên 5 |
|---|---:|---:|---:|---:|---:|
| Story Plan | 48 | 1 | 9 | 11 | 5 |
| Dàn cảnh đề xuất sẵn sàng | 8 | 1 | 49 | 2 | 0 |
| Dàn cảnh áp dụng | 8 | 1 | 49 | 2 | 0 |
| Writer | 8 | 1 | 49 | 2 | 0 |
| PDF | 8 | 1 | 49 | 2 | 0 |

Ở ba tầng nghiệm thu, cả 5 điểm dừng A/B đều chưa xác minh. Riêng B có 0 đạt, 0 trượt và 2 chưa xác minh ở mỗi tầng. Không có bản áp dụng cho hai ca này. Cả hai lần thử của mỗi ca đều bị chặn trước Writer.

### Bước lệch đầu tiên và kết quả sau sửa

1. **Chiếc khóa kéo.** Story Plan giữ hai lần kéo rồi dừng. Sau 503, cả hai ứng viên dàn cảnh đều cho Mai dừng tay ngay sau lần đầu, rồi kéo tiếp. Lần tự sửa chỉ đổi câu dừng sau cùng. Bộ kiểm chặn ở câu 4 cảnh một. Bản ghép cũng giữ lỗi chữ từ ứng viên đầu ở cảnh hai.
2. **Chiếc cúc áo.** Dấu hiệu sớm nhất quan sát được là lần kiểm dàn cảnh đầu bị chặn. Lần hai qua. Chưa thể kết luận mốc nào sai hoặc được sửa.
3. **Bát canh để phần.** Phần 5–6 của Story Plan nói đưa một phần về phía mẹ rồi mô tả bát đã đặt lúc buông. Thiếu động tác đặt riêng. Dàn thô đầu có động tác này nhưng mô tả thêm bát nguồn nên bị chặn. Lần hai sửa số bát nhưng mất động tác đặt. Bộ kiểm cho qua. Writer cảnh hai khối 6–7 và PDF giữ đúng lỗi đó. Điểm dừng vẫn đúng trạng thái. Kiểm dàn cảnh hoàn tất trước khi sinh Writer 49 ms.
4. **Chậu húng qua ngưỡng cửa.** Story Plan giữ 9/9. Lỗi sau đó là gián đoạn kỹ thuật khi sinh dàn cảnh. Chưa có ứng viên hoàn chỉnh để kết luận về mốc.
5. **A.** Lệch ở dàn cảnh. Cả hai lần đều vướng kiểm cách thể hiện lời thoại. Phát lại từng cảnh còn cho thấy lỗi tiền đề và trật tự. Không có lỗi HTTP.
6. **B.** Hai mốc kết xuất hiện ở đúng cuối hai cảnh của bản bị loại. Cảnh một vẫn sai thứ tự. Cảnh hai có dấu hiệu bị chặn nhầm khi nhận diện quan hệ giữa người quan sát và chi tiết được nhìn thấy. Phát lại bằng mã cùng SHA trả về đúng hai nhánh kiểm này. Không có yêu cầu kiểm tham chiếu, không chạy `ReferenceReview.clarify`. Lượt này chưa kiểm chứng hiệu quả của #846.

Đối chiếu v1.1 trên cùng năm hồ sơ có văn bản không đổi kết luận liền mạch hay nhãn điểm dừng. Với ca 02, chưa đủ bằng chứng để so quy tắc thay đổi giữa hai phiên bản. Giữ kết quả v1 độc lập.

## 3. Chất lượng và thời lượng

Chỉ **Bát canh để phần** có đủ Writer và PDF để đọc. Một lượt đọc bằng Codex QA. Chưa có người đọc độc lập hoặc diễn viên bấm giờ.

| Tiêu chí | Mức | Dẫn chứng trên bản chọn |
|---|---|---|
| Mở, thân, kết | Rõ | Cảnh 1 khối 3–5 mở ra hai chiếc bát. Cảnh 2 khối 3–4 đổi hướng bữa ăn. Khối 6–7 chia phần và dừng khi buông. |
| Quan hệ | Rõ | Cảnh 2 khối 2, 4 và 6 chuyển Vy từ người được chăm sóc sang người chủ động mời mẹ. |
| Thoại và im lặng | Rõ | Cảnh 1 im lặng. Cảnh 2 có hai lượt thoại, lời mời ăn cùng dẫn đến chia phần. Không lặp câu. |
| Kết và nhịp | Có dấu hiệu | Nhịp đặt còn thiếu. Các động tác nhìn, nghiêng người và co tay lặp lại làm loãng tương tác. |

Ước lượng 48 + 79 = **127 giây**, trong mục tiêu 120–180 giây. Cảnh một dưới khoảng nội bộ 53–79 giây. Cảnh hai nằm trong 67–101 giây.
Ước lượng cộng thời gian thao tác theo `performed_seconds` và thời gian thoại ở 190 tiếng mỗi phút, làm tròn từng cảnh. Chưa tính riêng khoảng nghỉ. Năm ca còn lại chưa đủ dữ liệu để đo hoặc chấm chất lượng toàn phim.

## So với lượt 01 và quyết định

| Chỉ số | [Lượt 01 · a9b0148](https://github.com/thomasMinh1995/firstframe-ai/blob/e4f2497a3c906efe5be869f22410d71e06185bb3/docs/evaluations/staging-family-films-2026-12-13.md#kết-quả-trước-khi-sửa-p0) | Bước 13 · 56ea7992 |
|---|---:|---:|
| Story Plan đã lưu | 5/6 | 6/6 theo trace |
| Dàn cảnh áp dụng | 2/6 | 2/6 |
| Writer hoàn chỉnh | 1/6 | 2/6 theo trace |
| PDF đã kiểm tệp | 1/6 | 1/6 |
| Yêu cầu, trong đó 503 | 34, gồm 6 | 42, gồm 3 |

Lượt 01 dừng gửi sau lỗi dịch vụ, giới hạn 24 yêu cầu mỗi nháp. Bước 13 cho phép tiếp tục cùng nháp sau lỗi tạm thời trong giới hạn 16. Không dùng chênh lệch này để quy kết hiệu quả riêng của model.

Ưu tiên giữ được gói kiểm khi đường truyền ngắt, rồi xử lý chặn nhầm và bỏ lọt trước Writer. Cần ví dụ công khai tách dấu hiệu quan sát khỏi tình huống sai người, phân biệt trạng thái với hành động vừa hoàn tất và kiểm mốc lặp sau tự sửa. Không nới điểm dừng để tăng số PDF.
