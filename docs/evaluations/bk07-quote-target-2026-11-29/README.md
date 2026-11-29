# BK-07 backend — Quote phải chạm đích nhận xét

Ngày 29/11/2026, nền `dev` tại `7e4239048673524a975a8565a3773a42553a9f00` sau merge #98 theo yêu cầu chủ sản phẩm. Nhánh `codex/ff-sb-08-feedback-source`, issue #126.

## Lỗi và bản sửa

Check dẫn cả đích và lân cận nhưng chỉ quote “Cha bắt máy.” từ lân cận vẫn được dùng để nhận xét card kết khác. Test trên nền: **5 failed, 1 passed**, đều do guard không từ chối nguồn sai đích; không dùng lỗi môi trường làm RED.

Adapter nay yêu cầu quote của check hỗ trợ nhận xét chạm văn bản trong card đích thực. Giữ quote qua card liền nhau, card lân cận cũ làm đích và uncertain không quote khi thiếu căn cứ. Check khác không bị ép về cùng đích. Chỉ kiểm liên kết văn bản, không suy rằng ngữ nghĩa nhận xét đã đúng.

Schema title nội bộ phân biệt hợp đồng mới. Runtime không nhận output shape cũ để né guard; dataset/correction/replay giữ ba shape cũ, kể cả bản đã có quote. Không migrate, thêm field API/dự án/UI, sửa output hoặc retry. Fake transport được cập nhật để dùng schema card của request, giữ assertions cũ.

## Kiểm chứng

- Cùng test RED/GREEN: `PYTHON_DOTENV_DISABLED=1 /private/tmp/firstframe-bk07-py313/bin/python -m pytest -q tests/test_review_quote_target.py`; sáu ca ban đầu xanh, bổ sung hai ca API bảo toàn project và không retry: **8 passed**.
- Full backend: **928 passed, 1 skipped** trên Python 3.13.14; một warning deprecation từ FastAPI/TestClient hiện có, không sửa dependency trong BK-07.
- Frontend: `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt; **28 suite**, không warning lint/build.
- Môi trường clone sạch, không env file; SQLite/dataset test riêng, không DB hoặc dữ liệu thật. Không thay lockfile/dependency của repo.
- Browser legacy `revision-targets.browser.cjs` không đạt trên frontend chưa thay đổi: timeout khi tìm/scroll nút trong panel ẩn theo bố cục cũ. Đã dừng suite, giữ log; không đổi assertion để làm xanh và không tính là bằng chứng hồi quy đạt. BK-07 frontend cần phép thử nguồn/đích theo đường mở panel hiện tại.

## Probe đối chiếu tối thiểu: chưa đạt

[Script và bảy input đóng băng](probe.py) chỉ chẩn đoán ngoài runtime, không lưu feedback hay thay prompt sản phẩm. Qwen `qwen2.5:7b`, digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`, temperature 0,3, context 16.384, timeout 180 giây. Trần 28 call / 1.800 giây; đã dùng **7 call / 21,203 giây**, chi phí API 0. Đã dừng trước ba lượt xác nhận và trước toàn phản hồi/ca giữ lại.

- Hỏi ai ăn được đánh dấu aligned; tiết lộ người ăn là mismatch nhưng lý do bằng tiếng Trung và không chỉ rõ lựa chọn bị vi phạm.
- Hành động bị cấm có mặt được đánh dấu mismatch; bản chỉ đứng trong bếp cũng bị báo mismatch. Chưa phân biệt đúng bản tuân thủ.
- Quyền thêm động tác được đánh dấu aligned khi có, mismatch khi không có. Cả hai quote đều lấy từ lựa chọn tác giả thay vì đoạn văn.
- Hai lựa chọn xung đột bị đánh dấu mismatch, không trả về uncertain để hỏi tác giả; lý do tiếp tục bằng tiếng Trung.

Không coi JSON hợp lệ, 4/7 nhãn trùng kỳ vọng hoặc guard từ chối là chất lượng đã đạt. Giữ mọi output, không retry, đổi model, nối dài prompt hoặc thêm judge/pipeline. Phần hiểu ràng buộc/suggestion của #96 vẫn mở. Không dùng bộ probe làm ca giữ lại hoặc nghiệm thu toàn critic.

Raw evidence ở workspace `artifacts/bk07-quote-target-20261129` (manifest, bảy request/output thô, model/config, thời gian, RED/GREEN và checksum). SHA-256 của `sha256.txt`: `819763e3098007b647dc84cf92a55595368cda11eda6cdbd604db909bca6906b`. Tái lập bằng script trên với output mới, `PYTHON_DOTENV_DISABLED=1`; các round 2–4 chỉ dùng sau khi đọc và chấp nhận toàn bộ round 1. Script từ chối ghi đè attempt và giữ trần ngân sách. Đây là bằng chứng đọc của agent; không có kết luận người đọc độc lập.

## Review phạm vi

Đã đọc runtime, schema, dataset correction/demo replay và các guard nguồn/cặp card. Không có API/UI/schema dự án mới, không ép card sửa luôn làm đích, không mở rộng regex theo đạo cụ/fixture. Quyết định bỏ pilot ngày 29/11 là thay đổi phạm vi của chủ sản phẩm, không chứng minh sản phẩm đạt chất lượng. BK-07 frontend tiếp theo chỉ làm rõ đích chính/ngữ cảnh dựa trên metadata đã có.
