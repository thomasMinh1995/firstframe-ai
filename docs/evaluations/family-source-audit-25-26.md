# Đối chiếu 58 mốc trên hai lượt FirstFrame đã lưu

Ngày 25/12/2026 · #342 · [Kế hoạch](../plans/family-scene-evidence/plan.md)

**Sai khác về nguồn chỉ giải thích một ca mỗi lượt.** Khi đọc lại cùng bản theo brief gốc, *Chiếc cúc áo* đạt thêm một mốc ở cả năm công đoạn. *Bát canh để phần* vẫn trượt. Các ca dừng trước Writer tiếp tục thiếu bằng chứng PDF. Đổi cách đọc không làm tăng số bản in.

## Nguồn có hiệu lực

Đối chiếu [manifest v1](../../demo/evaluations/family-short-film-golden-v1/manifest.json), [bốn ca mở](../../demo/evaluations/family-short-film-golden-v1/cases.json) và hai ca hồi quy riêng của QA với [bảng nguồn #405](screenplay-quality-rubric-v1-1/working_set.json) cùng bảng riêng đã khóa. Kiểm SHA-256 hai tệp dữ liệu, mã chuẩn hóa hai bảng và từng ca. So từng dòng với nguyên văn ý tưởng và các ràng buộc tham chiếu. Hai brief lưu trữ khớp SHA và cả ba trường tiêu đề, ý tưởng, ràng buộc trong gói gốc.

| Nhóm | Ràng buộc | Cảnh | Vào | Hành động | Dừng | Tổng mốc |
|---|---:|---:|---:|---:|---:|---:|
| Chiếc khóa kéo | 5 | 2 | 2 | 5 | 2 | 9 |
| Chiếc cúc áo | 5 | 2 | 2 | 5 | 2 | 9 |
| Bát canh để phần | 4 | 2 | 2 | 5 | 2 | 9 |
| Chậu húng qua ngưỡng cửa | 3 | 2 | 2 | 5 | 2 | 9 |
| A/B gộp | 8 | 5 | 5 | 12 | 5 | 22 |
| Tổng | 25 | 13 | 13 | 32 | 13 | 58 |

Cả 84 dòng đối chiếu được với nguồn trong 6 brief. Gồm 58 mốc, 13 phần tự do và 13 điều cấm. Mỗi dòng có cảnh, mã mốc, dẫn chiếu ý tưởng hoặc R1…Rn và nội dung. Ở bản đọc từ brief, cả 58 mốc sau hiệu chỉnh đều truy ra nguồn. Điều đó không đồng nghĩa mọi chi tiết trong lời giải v1 đều bắt buộc.

| Loại | Cách quyết định | Ví dụ |
|---|---|---|
| Yêu cầu chốt | Giữ cả người, vật, số lần, thứ tự và trạng thái khi cắt. | Mai kéo hai lần rồi dừng, vải vẫn mắc. |
| Hệ quả logic | Kiểm tính tương thích của hai nhịp, không đòi thêm một câu tả. | Đặt bát và buông có thể cùng câu nếu thấy rõ việc đặt đã hoàn tất trước khi buông. |
| Phần tự do | Đọc giá trị tương tác, không lấy một cách diễn thành luật. | Huy có thể quan sát hoặc giữ vải nếu brief chưa chốt. |
| Điều cấm | Tính cả nhịp trước và sau mốc, kể cả trong cùng một khối. | Đưa chậu qua ngưỡng sớm rồi quay lại vẫn vi phạm. |

Bản sinh mới dùng brief, câu trả lời và quyết định tác giả đang có hiệu lực. Viết tiếp một bản đã duyệt còn phải giữ phần tác giả đã chốt ở phiên bản đó. Không đưa mốc do QA thêm vào prompt. Bảng mới không sửa ngược dữ liệu đã khóa.

## Đối chiếu cùng đầu ra

Codex đọc lại 12 hồ sơ bằng [v1](screenplay-quality-rubric-v1/README.md) và [v1.1](screenplay-quality-rubric-v1-1/README.md). Cả 12 kết quả v1 trùng JSON đã lưu. Mỗi ô dưới đây là **đạt / trượt / chưa xác minh** trên 58 mốc. Chỉ tính đề xuất đã lưu chính thức. Bản bị từ chối dùng để tìm nguyên nhân và không thay cho bản thiếu.

| Lượt | Phiếu | Story Plan | Đề xuất | Duyệt | Writer | PDF | Ca đạt liền mạch |
|---|---|---|---|---|---|---|---:|
| 25 | v1 | 57/1/0 | 34/2/22 | 34/2/22 | 34/2/22 | 34/2/22 | 2/6 |
| 25 | v1.1 | 58/0/0 | 35/1/22 | 35/1/22 | 35/1/22 | 35/1/22 | 3/6 |
| 26 | v1 | 57/1/0 | 25/2/31 | 25/2/31 | 25/2/31 | 25/2/31 | 1/6 |
| 26 | v1.1 | 58/0/0 | 26/1/31 | 26/1/31 | 26/1/31 | 26/1/31 | 2/6 |

- Lượt 25 dùng ứng viên ghép `7ea8ab650c13b4d13653d836c8247862081da085` trên VM. Có 4 PDF, 2 ca chặn. PDF có 7 điểm dừng đạt, 1 trượt, 5 chưa xác minh. Hồ sơ Langfuse khớp 57/57 lượt gửi, gồm 6 lỗi 503.
- Lượt 26 dùng [dev e4da84b8](https://github.com/thomasMinh1995/firstframe-ai/commit/e4da84b84478ddc1ff902d4db16b6df0d5713f5e). Có 3 PDF, 3 ca chặn. PDF có 6 điểm dừng đạt, 7 chưa xác minh. Hồ sơ khớp 43/43 lượt gửi, gồm 1 lỗi 503.
- So nhãn và dẫn chứng trên 580 dòng gốc. Chỉ 10 nhãn thay đổi. Cả 130 dòng điểm dừng giữ nguyên, kể cả vị trí thiếu bản. Hai lượt sinh khác nhau nên không dùng chênh lệch giữa hai hàng v1 để kết luận chất lượng mã.
- Thời lượng ước tính từ khối hành động và lời thoại sau lọc ở 7 PDF đều trong 120–180 giây. Chưa đo diễn trọn cảnh hay có phiếu người đọc độc lập. Giữ riêng bốn tiêu chí nội dung. Lượt 26 còn lỗi chữ và thoại trễ trong *Chiếc khóa kéo* dù đạt các mốc.

## Bước lệch đầu tiên và căn cứ

**Chiếc cúc áo.** Cả hai lượt đổi C2/action-2 từ trượt thành đạt ở Story Plan mục 5, trường action của cả hai bản dàn cảnh, Writer và bản in. Ý tưởng và R2–R3 yêu cầu xỏ chỉ, khâu rồi đặt áo. Bản trước đây đã duyệt có phối hợp giữ vạt. Brief dùng cho hai lượt sinh mới không khóa việc giữ vạt.

- Lượt 25, Huy giữ cổ áo. Cảnh 2, khối 6–8 có hành động giữ phẳng, đâm kim và siết chỉ, đối chiếu trang 1–2.
- Lượt 26, Huy quan sát. Cảnh 2, khối 9 và 11 trang 2 cho thấy mẹ luồn kim rồi siết cúc. Thuộc tính áo đã khâu mà thiếu hành động khâu vẫn phải trượt.

**Bát canh để phần.** Cả hai lượt lệch từ đề xuất dàn cảnh và còn lỗi tới trang 1. Lượt 25 đặt lồng bàn ngay trước khi thấy hai bát rồi lặp mốc ở cuối cảnh 1. Lượt 26 cảnh 2 khối 7 chỉ đưa về phía mẹ. Khối 8 đã buông kèm mệnh đề mô tả bát đã đặt. Câu cuối đúng chưa chứng minh thao tác đặt trước đó.

**Phần bị chặn.** Với *Chậu húng*, kiểm cả hướng di chuyển trước điểm dừng và sự thống nhất trước khi chuyển. Cần xác minh riêng từng cảnh trước khi giữ. Phiếu chi tiết A/B và dẫn chứng riêng nằm trong hồ sơ QA, không đưa vào Git.

## Cách tái lập

1. Dùng đúng thư mục từng lượt có capture, case, sheet, score, trace và các snapshot. Từ backend chạy lệnh của [phiếu v1.1](screenplay-quality-rubric-v1-1/README.md) với bảng đúng nhóm. Đối chiếu JSON v1 với score gốc trước khi chấm lại.
2. Kiểm dấu băm, đọc lại từng mệnh đề đổi nguồn, ghi khối, trang PDF, phạm vi tự do và điều cấm. Kiểm lựa chọn và hệ quả cùng cách tính thời lượng. Giữ trống phần thiếu. So từng dòng theo lượt, ca, tầng và mã mốc. Kiểm lại cả nhãn và dẫn chứng của từng điểm dừng.
3. Lưu phiếu ngoài Git. Dùng cùng bốn ca mở và hai ca hồi quy QA ở #310, thay cách định danh bộ nguồn, giữ nguyên mã v1 mà bộ chấm đã khóa. Đợt đối chiếu này không gửi yêu cầu model hay thay đổi cấu hình staging.
