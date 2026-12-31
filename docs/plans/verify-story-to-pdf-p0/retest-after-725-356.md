# Chuẩn bị kiểm lại #353 sau #725 và #356

**Đã squash hai PR. Chưa chạy lại lô nghiệm thu #353.** Báo người giao việc trước khi mở lô mới. Không bật billing. [Lô 29/12](staging-af183b6b.md) dừng trước ca 06 sau hai lỗi 503 và có 3/6 PDF. Kết quả cục bộ và phát lại dưới đây được giữ riêng.

## Đối chiếu sau merge · 29/12/2026, giờ Việt Nam

1. [#888](https://github.com/thomasMinh1995/firstframe-ai/pull/888) đã squash lúc 15:41 vào [`517b675b`](https://github.com/thomasMinh1995/firstframe-ai/commit/517b675b2e430d7c1b1d8e38b9efc118b11f5b7a). [Triển khai trung gian](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52483903644) thành công.
2. GitHub vẫn ghi nhận nền cũ cho [#889](https://github.com/thomasMinh1995/firstframe-ai/pull/889). Đã cập nhật nhánh PR lên nền `517b675b`. SHA mới `b21a979e76be04d1925d860202fa969c1947da49` giữ nguyên 140 dòng thay đổi. Đối chiếu lại diff, review và kiểm tra PR đạt. Cả bốn kiểm tra CI đạt lại trước khi squash lúc 15:49 vào [`9f52efde`](https://github.com/thomasMinh1995/firstframe-ai/commit/9f52efded4613f81dd5b635f2d2c4ea429ce94e4).
3. Đã kiểm tra lịch sử từng commit, đồng bộ an toàn từng lần. Local và origin cùng có `dev` đi từ `af183b6b` qua `517b675b` tới `9f52efde`. `main` cùng ở `180612ad`. Giữ mở #725, #356 và #353.
4. Trên checkout sạch `9f52efde`, 82/82 kiểm thử liên quan đạt. Cây mã trùng bản đã ghép thử. Sáu đầu vào khớp, lưu và đọc lại được qua SQLite tạm. Đã khóa bộ chạy QA riêng theo SHA mới, chính sách 31, cấu hình workflow và 16 prompt. Chạy thử 6/6 ngoại tuyến, 0 lượt gửi model, chưa cấp quyền chạy lô.

### Điều kiện tại 16:00

- [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52485078819), [Screenplay mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52485078841) và [triển khai staging tự động](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52485078920) thành công trên `9f52efde`. Đã kiểm tra HTTPS trong workflow.
- Kiểm tra chỉ đọc trên VM xác nhận backend healthy. Nhãn image `sha256:c10d7932e556…`, SHA runtime và mã ứng dụng khớp với bản đã kiểm. Dấu băm mã ứng dụng là `3e181873f45a735ff0b9a44e17c652c76fd1ea47bba54a3a9bd500bc1b27a4f1`. Tracing đang bật, kiểm tra qua API đọc đúng dự án Langfuse staging. Chưa phát sinh trace của ca mới.
- Xác nhận model `gemini-3.5-flash-lite` và giới hạn runtime 16 lượt/ca, 180 giây/yêu cầu. Lúc 15:51 và 16:00, Cloud Billing báo tắt cho dự án Gemini. Cloud Monitoring ghi nhận 48/500 lượt ngày, còn 452 theo số liệu đã ghi. Mức dự phòng là 96 lượt. Không thấy tiến trình QA dùng chung đã biết trên máy. Chưa giữ chỗ quota, số liệu giám sát có thể trễ.
- **Sẵn sàng cho bước xác nhận cuối trước khi chạy.** Chưa khởi chạy container nghiệm thu hoặc gửi brief lên staging. Cần xác nhận lại hạn mức, image, cấu hình thực trong container QA cách ly, SQLite tạm và Langfuse ngay trước lô. Dừng nếu có thay đổi hay thiếu bằng chứng. Lỗi 503 của lô trước vẫn là rủi ro chưa kiểm chứng.

## Hai thay đổi độc lập

| Issue | Nhánh và commit | Kiểm thử trọng tâm |
|---|---|---|
| #725 | `fix/verify-transfer-and-count` · `9d228c7043e7d3b5ff3dcb9fa59b6511764ccd1e` | Lần đầu 9 trượt, 13 đạt. Thêm một ca trượt về chỉ dẫn sửa sai. Sau sửa 23/23 đạt, gồm checkpoint chính sách 30. |
| #356 | `fix/check-story-review-claims` · `b03126d5aeff3be2ad1ffe255edc693e41f0f91f` | 11 trượt, 4 đạt trên nền. Sau sửa 15/15 đạt. |

Nền chung `af183b6b5098666e59595c7fab522c6ca1187c51`. Nội dung hai nhánh được ghép thử trong checkout biệt lập. Không dùng SHA thử nghiệm làm SHA triển khai.

### Kiểm thử kỹ thuật trước khi merge

- [PR #888](https://github.com/thomasMinh1995/firstframe-ai/pull/888) cho #725 thay đổi 129 dòng. Bộ backend riêng đạt 11.253 bài.
- [PR #889](https://github.com/thomasMinh1995/firstframe-ai/pull/889) cho #356 thay đổi 140 dòng. Bộ backend riêng đạt 11.245 bài.
- Đã kiểm tra issue và diff trước, sau khi mở từng PR. Tự review toàn bộ thay đổi và đối chiếu patch-id trên GitHub với bản cục bộ. CI đạt 4/4 ở từng SHA, gồm backend, frontend, browser và screenplay mobile. [Checks #888](https://github.com/thomasMinh1995/firstframe-ai/pull/888/checks) · [Checks #889](https://github.com/thomasMinh1995/firstframe-ai/pull/889/checks). Tại thời điểm kiểm tra, cả hai PR còn mở, không xung đột, chưa có review bên ngoài và chưa merge.
- Mỗi bộ có 1 bài bỏ qua và 7 cảnh báo Pydantic. Chạy `python -m pytest -q -n 3 --dist=worksteal --tb=short` với Python 3.13, tắt dotenv, SQLite tạm và chặn kết nối ngoài. Khi ghép thử, 1.808 bài liên quan đạt.
- Frontend qua typecheck, lint, 57 bộ kiểm thử, build và kiểm tra diff. Trình duyệt trên localhost với dữ liệu QA đạt 62/62 ở 320 và 390 px.
- Kiểm tra tự động từ chối thao tác đồng bộ có thể ghi lên hai nhánh chung. Đối chiếu chỉ đọc với origin cho thấy `dev` cùng ở `af183b6b`, `main` cùng ở `180612ad`. Giữ nguyên cả hai nhánh.

### #725 · Động tác trước điểm dừng

- Ca 03 trên bản đã lưu bị chặn ở cả dàn cảnh và Writer với `missing_action`. Bản đối chứng có động tác đặt đúng chỗ được nhận. Liên kết “một phần” với vật vừa được cùng người nhấc trong cùng nhịp. Không suy diễn qua câu khác, sai vật hay ý định.
- Ca 04 qua kiểm lời đếm và cùng nâng. Bản gốc vẫn chưa đủ bằng chứng cả hai cùng buông. Đã đổi chỉ dẫn sửa để yêu cầu xác nhận hành động đó, tránh bảo xóa phần sau lúc một người dừng bước. Bản tự sửa cũ bị chặn do chữ hỏng. Ca 05 vẫn bị chặn, không sửa luật theo đáp án kín.
- #704 giữ 12/12 đúng và loại 32/32 sai. Nhãn cũ sau #854 còn một sai khác giữa v1 và v1.1 và 3 cảnh chưa xác minh. Không tự hạ chuẩn v1.

### #356 · Nguồn và ý nghĩa

- Kiểm lại tại điểm công bố với 5 phản hồi cũ. Ca 01 và 03 bị chặn vì nhận xét về điểm cắt thiếu căn cứ. Ca 02 và 04 bị chặn vì mã nội bộ. Ca 05 đủ điều kiện công bố. Không sửa nhãn thay model và không thêm lần gửi.
- Đã thay hướng dẫn Gemini tiếng Việt và tiếng Anh. Cần kiểm cả **khả năng tạo góp ý hợp lệ** ở lượt mới. Từ chối 4 phản hồi cũ chưa chứng minh Gemini sẽ hiểu đúng hơn. Đối chiếu trước và sau chỉ ở bước có cùng dữ liệu đầu vào, không nối checkpoint sai cấu hình.
- Giữ kiểm tra xưng hô đã có trong `test_critic_dialogue_evidence.py`. Khi chấm lại, tách lời thoại thực sự khỏi lời kể, ý định và chữ trên đạo cụ. Ghi riêng ca không có góp ý hợp lệ.
- BK-07 với dữ liệu đã lưu đạt 7/7 nhãn và nội dung ở cả hai lượt. Nhóm mở rộng 4/4 nội dung, 3/4 nhãn. Giữ riêng `gate-question` với nhãn đã lưu là `uncertain` và kỳ vọng `aligned`.

## Điều kiện trước khi chạy lại

- [x] 6/6 đầu vào khớp checksum, lưu và đọc lại bằng SQLite tạm. Bộ chạy thử nhận đủ 6 ca, 0 yêu cầu model. Hai mẫu độc lập #367 giữ niêm phong.
- [x] So với `af183b6b`, thay đổi cấu hình chỉ gồm `author_scene_policy` từ 30 lên 31 và dấu băm `gemini_plan_review`. 16 tệp prompt không đổi. Dấu băm workflow khi ghép thử là `2bbb87e03774baa0c2994ad4be8b3b91cbdae94897a82c5e32cfd843d7c336a3`.
- [x] Khóa lại bộ chạy và kiểm 6 ca ngoại tuyến theo đúng SHA squash cuối. Không dùng khóa phiên bản cũ hay chèn bản vá vào image.
- [ ] Sau khi đã báo người giao việc và được đồng ý chạy, kiểm tra lần cuối như trên. Kiểm tác vụ dùng chung. Trần 16 lượt mỗi ca gồm thử lại, 180 giây/yêu cầu, dự kiến 150–300 nghìn token và 20–35 phút.
- [ ] Sáu dự án mới, mỗi brief một lượt. Theo [phiếu và điều kiện dừng đã chốt](readiness-19274263.md). Giữ v1 và v1.1 riêng. Không chạy bù ca 06, không cộng kết quả cũ. Chấm riêng ID, phiên bản, nghĩa, nhãn và nội dung hiển thị. Chưa đủ bằng chứng để đóng issue hoặc bắt đầu Screenplay Version Comparison.
- [ ] Kiểm 6/6 liền mạch theo v1, 58/58 mốc và 13/13 điểm dừng. Hai ca A/B cần đạt riêng 5/5 ở mỗi tầng dàn cảnh, Writer và PDF. Mở cả 6 PDF, đối chiếu phiên bản, nội dung, thứ tự khối và thoại lặp. Ghi riêng thời lượng ước tính và thời lượng đọc có bấm giờ, mục tiêu 120–180 giây mỗi phim.
