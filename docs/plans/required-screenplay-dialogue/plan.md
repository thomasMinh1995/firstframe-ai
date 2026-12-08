# Giữ lời nhờ bắt buộc khi tạo cảnh

- Loại `fix`. Issue [#289](https://github.com/thomasMinh1995/firstframe-ai/issues/289) theo dõi ca H02 trong [#96](https://github.com/thomasMinh1995/firstframe-ai/issues/96). Tiếp tục PR #154, nhánh `fix/required-screenplay-dialogue` vào `dev`. RED tại `7fd02fe`, đồng bộ với `2b6a222` trước lần kiểm cuối. Giới hạn 499 dòng toàn PR.
- Khóa ca H02 trước khi sửa: lời Luân phải ở khối thoại, hướng tới Tín và đứng trước hành động Tín dời chậu. Giữ điểm cắt ở bánh trước chưa qua vạch. Dùng nguồn tác giả đã xác nhận để ràng buộc lời nhờ. Giữ cách xử lý hiện hành cho lời thoại tùy chọn và sửa từng đoạn.
- RED trên dev: phát lại đầu ra đã sai H02 và kết quả bỏ sót lượt thoại. GREEN dùng đúng ca kiểm, gồm ca đúng có thể dùng được và bản lưu nguyên vẹn. Kiểm đường tạo nháp dùng chung bộ viết cảnh và giữ các kỳ vọng cũ.
- Chạy pytest, các cổng frontend và kiểm toàn diff. Nếu có Ollama cục bộ và model đã khóa, dùng dữ liệu H02/H01 hư cấu đã lưu trong thư mục tạm để xác minh hành vi. Ghi rõ kết quả phát lại và kết quả gọi model.

## Bằng chứng

- RED trên `dev`. Ca H02 sai người nhận, thiếu lượt thoại, sai thứ tự và sai người nói đều được trả về `ready`. Lượt tái hiện điểm cắt đỏ trên bản chỉ ràng buộc lời nhờ.
- Mẫu hỗ trợ là hai nhân vật được nêu đích danh trong nhịp dàn cảnh đã xác nhận, người nghe có hành động ngay sau lời nhờ. Với câu kết dạng “Cắt trước khi…” nhận diện được, yêu cầu khối hành động cuối giữ rõ việc đó chưa xảy ra.
- Qwen 2.5 7B cục bộ, cùng digest và cấu hình đã khóa. Hai lượt xác nhận cuối H02 đúng lời nhờ của Luân, hành động của Tín và bánh trước chưa qua vạch. H01 đối chứng giữ im lặng, giấy đứng yên và đèn báo sáng lại.
