# Giữ thao tác chuẩn bị đúng vị trí trong Story Plan

- Fix #740, nhánh `fix/keep-preparation-before-completed-work` từ `dev` ở `c6704fea9dad2477ed020118b498698b4988caaa`. [Một PR](pr-1-body.md) độc lập với #729. Dự kiến 90–140 dòng thay đổi kể cả kiểm thử và kế hoạch, trần 499.
- Liên quan [giữ ranh giới cảnh](../family-film-workflow-reliability/plan.md) và #725. Trong lượt mới, đề xuất xỏ chỉ của người nhận được nối sau khi người giúp đã khâu và đặt áo xuống. Phát lại cùng dữ liệu ở 9610f9e và 18ab973 đều tái hiện.

## Trình tự và điều kiện đạt

1. Từ backend cô lập chạy `python -B -m pytest -q tests/test_story_preparation.py`. Chứng minh lời đề xuất lặp làm đổi người, sai thứ tự sau khi đã đặt vật. Giữ các ca đối chứng vốn đã đạt.
2. Chỉ loại đề xuất bổ sung đã được nguồn thực hiện trước khi hoàn thành việc. Giữ mốc đầu, câu kết và phần việc của tác giả, lời kể, hành động góp tay có căn cứ, vật khác và lượt lặp được yêu cầu. Giữ nguyên đề xuất thô để truy vết. Không thêm cử chỉ từ đáp án, thay model, prompt, schema hay ngưỡng chấm.
3. Chạy lại cùng bộ test đến khi xanh, thử ghép với #729 trên dữ liệu đã lưu, chạy backend, frontend, Chrome 320/390 và CI. Đối chiếu bước đầu sai trên trace, các bản lưu và PDF nếu có theo [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md). Không đổi billing.

## Hai cách lỗi xuất hiện

- Trên dev, sáu biến thể của thao tác xỏ chỉ trượt. Thêm đối chứng đổi người giúp trong phép thử rửa rau để loại khả năng tên người nhận trùng với tên đứng cạnh động từ. Kết quả 7 trượt, 17 đạt trên 24 bài.
- Cùng lượt kiểm còn có đề xuất chuẩn bị một vật chứa rỗng sau khi đã chia đủ vào hai vật có sẵn. Kiểm riêng trạng thái trước/sau khi chia, giữ đề xuất nếu có vật khác hoặc tác giả yêu cầu. Bổ sung phép thử trước khi sửa, dự toán tổng 145–195 dòng.

## Theo đến điểm dừng

- Tại lượt kiểm trực tiếp, hành động chuẩn bị được chuyển lên trước khi chia, nhưng vật đặt ngoài vật đỡ và phần viết đệm vẫn tả vật rỗng sau khi đổ vào. Mở rộng kiểm cho cùng thao tác, không đổi lời tác giả. Chỉ chặn mâu thuẫn có cả trạng thái chốt rõ và bằng chứng đưa vật ra ngoài mà chưa đưa về. Ghi lỗi đúng cảnh để giữ các cảnh đã đạt.
- Thêm `tests/test_preparation_at_cut.py` vào lệnh hồi quy. Kiểm đỏ trên dev trước khi sửa dàn cảnh và Writer. Có đối chứng đặt lại, chưa thao tác, trích thoại, không có mốc vị trí và đề xuất dừng đúng.
- Bản trước mở rộng có 10/42 bài trượt trên dev, 42/42 đạt sau sửa, giữ nguyên mở và kết khi phát lại hai đề xuất trên staging. Dự toán cập nhật 290–380 dòng cho cả PR. Lượt kiểm sáu brief tiếp theo dùng bản ghép ở checkout riêng và SHA riêng, giữ nguyên dữ liệu lượt trước.

## Nhịp dẫn vào hành động duy nhất

- Phát hiện thêm nhịp chuẩn bị được đề xuất cho trước một hành động nhưng lại bị ghép sau hành động đó. Bổ sung vào `tests/test_story_preparation.py` mẫu độc lập với người hát. Chỉ đặt vào trước khi xác định được người, động từ và đúng một lần thực hiện. Không di chuyển mốc khóa, lời nói, yêu cầu có chủ đích và nhịp của người khác.
- Bản 65 bài kiểm hiện có 20 trượt trên dev và 65 đạt sau sửa. Chạy lại từ dev và nhánh sửa sau khi thêm đối chứng. Giữ trần 499 dòng và ghi số thực tế khi mở PR.

## Kiểm trước khi mở PR

- 81 bài trong hai tệp hồi quy. Cùng bộ kiểm trên `c6704fe` có 28 bài trượt, 53 bài đạt. Sau sửa cả 81 đạt. Phát lại ba bản đã lưu giữ nguyên phần mở và kết. Đối với nhịp lấy hơi, một câu chứa “trước khi” vẫn có thể đúng nghĩa ở cấp plan. Bản ghép đã sắp xếp lại để có đúng thứ tự khi diễn.
- `cd backend && python -B -m pytest -q` tại checkout Git cách ly có 6.010 bài đạt, một bài lịch sử bỏ qua, bảy cảnh báo Pydantic. Bản sao thiếu thông tin Git từng vướng sáu bài cấu hình thử model. Đã chạy lại nguyên bộ trên checkout Git có cùng nội dung ứng dụng và kiểm thử.
- Frontend qua typecheck, lint, 50 nhóm kiểm và build. Mobile Chrome đạt 28/28 ở 320 px và 28/28 ở 390 px. Kiểm ghép với #729 và tệp thử mới trên dev ở `70c9897` đạt 1923 bài trên 35 tệp.
- Ghi SHA, CI và nghiệm thu trực tiếp trong mô tả PR và hồ sơ chạy cùng kế hoạch. Tách việc đối chiếu cùng một đầu vào khỏi việc sinh sáu dàn cảnh mới. Giữ hai ca kiểm cuối riêng.

## Kiểm chủ thể ở lần tự sửa

- Sau [PR #745](https://github.com/thomasMinh1995/firstframe-ai/pull/745) bản `0c7749f` đạt CI, khi thử chung phát hiện cảnh chỉ có một người vẫn bị từ chối khi dùng tên ở mốc đặt vật. Kiểm lại trên `1f1fbc06d1b0328ba1e885473e292222a65536d0`. Giữ PR độc lập, dự toán 405–470 dòng.
- Trước khi kiểm lần hai, chỉ quy về đại từ tác giả ở câu cuối khi brief lẫn trường nhân vật cùng chỉ một người và động tác, vật, vị trí đều khớp. Không sửa cảnh đã giữ, hành động lặp, đoạn dư hoặc đề xuất có nhiều cách hiểu. Giữ nguyên kiểm trên bản người dùng chỉnh.
- Chạy `cd backend && python -B -m pytest -q tests/test_preparation_at_cut.py -k retry` trên dev và nhánh trước sửa. Kỳ vọng ca tên riêng đúng bị chặn chuyển thành đạt, ca phản chứng giữ nguyên. Phát lại cùng đề xuất trước khi chạy mới, rồi kiểm toàn bộ backend, frontend, Chrome, review, CI và lưu nghiệm thu như trên.

### Phân biệt lần thử đầu và lần dịch lại

Khi người đang đọc mở một trang rồi đưa nó sang chỗ khác, kiểm lần thử ngay tại đó. Từ đầu nhánh `25ea6e2`, giữ cùng PR và tối đa 65 dòng bổ sung.
- Viết kiểm đỏ cho cuốn vở trên nền và đầu nhánh. Chỉ nối đại từ với vật vừa mở khi không thay vai hay vật trong cùng câu. Mở trang, định dịch, trích lời và chỉ nhìn đều chưa phải di chuyển.
- Đối chiếu vị trí hành động trước trở ngại, không thay đổi điểm dừng, không suy ra di chuyển cả thiết bị chỉ từ một bộ phận. Phát lại độc lập trước khi kiểm lại các bước sau trên staging.

### Sau lượt 11 · #745
Bản `f2e27dc` còn bỏ sót lần dịch ngắn có hướng trước trở ngại. Trên `ad101f8` và nhánh hiện tại chạy `python -B -m pytest -q tests/test_preparation_at_cut.py tests/test_story_preparation.py`. Tái hiện bằng bài thử độc lập rồi chỉ nhận động tác chủ động của đúng người với chính vật cần dịch. Giữ chặn khi sai thứ tự, đổi vật, chưa làm hoặc không rõ hướng. Không dùng cử động nhỏ làm bằng chứng dời xong đồ vật. Dự toán thêm 9–15 dòng. Kiểm lại backend, web, mobile, CI và sáu brief.
