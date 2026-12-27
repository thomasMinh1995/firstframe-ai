# Phim gia đình 5–7 phút · #409

[Plan và quy tắc quyết định](../../../docs/plans/prepare-longer-family-film-briefs/plan.md) · [Brief và mốc](cases.json) · [Căn cứ v1.1](working_set.json) · [Checksum](manifest.json).

| Chuyện | Bản phát triển | Quyền dùng |
|---|---|---|
| Chiếc khóa kéo | Mai để hộp cơm rỗng ở ngoài trước hai lần kéo. Sau khi ba chà nến, Mai tự xếp lại áo để mang hộp theo trước lúc kéo thử. | Tác giả duyệt riêng ngày 27/12/2026 |
| Chiếc cúc áo | Huy chọn màu chỉ khác. Mẹ làm theo. Huy cuốn chỉ thừa vào bìa trước khi mẹ đặt áo. | Tác giả duyệt riêng ngày 27/12/2026 |
| Vạch bút chì | Ba mới nghỉ hưu học đong gạo cho hai người khi con gái đổi ca. Lần tự đong lại cho thấy ba đã nhớ phần con. | Chuyện mới |
| Chủ nhật đầu tiên | Con định bán bún thay mẹ. Mẹ khoanh chữ “con” trên bảng. Hai người quyết định cùng nghỉ. | Chuyện mới |

Hai bản phụ có đuôi `-time` chỉ thay 2–3 thành 5–7 phút trong ý tưởng và ràng buộc [gốc](../family-short-film-golden-v1/cases.json). Giữ nguyên hai điểm cắt mỗi chuyện. Khi đọc từ brief, Huy giữ vạt áo là lựa chọn. So hai bản này với bản gốc trước, sau đó với từng bản `-extended` đã duyệt. Không ghép hai chuyện mới vào cặp. Bốn chuyện, sáu đầu vào dài, không thay sáu ca hồi quy.

Ngày 27/12/2026, tác giả duyệt riêng tình tiết hộp cơm cho `chiec-khoa-keo-extended` và chọn chỉ cho `chiec-cuc-ao-extended`. So với [bản đề xuất](https://github.com/thomasMinh1995/firstframe-ai/blob/953c1629f7c77d4a9743e1cdc810f7268626f7d1/demo/evaluations/family-film-duration-v1/cases.json), bản r2 chỉ đổi trạng thái và phiên bản hai ca này. Cả sáu đầu vào có cùng checksum gửi model như trước.

## Kiểm trước khi mở nháp

1. Chạy `shasum -a 256 -c SHA256SUMS` trong thư mục này và `python -m pytest -q tests/test_duration_cohort.py` từ backend cách ly. `dataset_sha256` băm byte của cases.json. `case_sha256` và `audit_sha256` dùng hàm `digest` của bộ chấm. R1…R6 chỉ ràng buộc theo thứ tự trong brief.
2. Chọn đúng ID. Dùng `scripts.metric_v1_1.duration_brief(case, audit)` với ca nguyên vẹn và toàn bộ working_set.json. Kiểm SHA-256 của `pydantic_core.to_json` trên kết quả với `input_sha256`. Chỉ gửi kết quả này. Không gửi mục tiêu, đáp án hay nhãn QA.
3. `ready` cho phép dùng dữ liệu khi đạt điều kiện bước 14. `pending` chặn cả xuất brief và mở phiếu. Sau duyệt, lưu xác nhận theo từng ID, tạo phiên bản kế tiếp, băm lại và kiểm lại. Không đổi cờ trong hồ sơ cũ.
4. Ghi `dataset_version=family-duration-v1-r2`, `brief_version=duration-v1-r2` cho hai bản mở rộng, `duration-v1` cho bốn bản còn lại, ID và hash bộ vào capture. Ghi bằng chứng theo v1, chấm [phiếu v1.1](../../../docs/evaluations/screenplay-quality-rubric-v1-1/README.md) bằng bảng nguồn của chính bộ này. Mốc nối đọc từ trạng thái dừng cảnh trước và đầu cảnh sau. Số giây giả lập trong test chỉ kiểm phép cộng.
