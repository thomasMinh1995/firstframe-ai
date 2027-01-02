# Biên bản kỹ thuật P0 · 24 nhóm

## Phạm vi

Bản thử cục bộ `e39229a69de7d753e40c7e0988460f35d8859505` ghép các đầu PR dưới đây, gồm sửa tích hợp `5439a7fd` và dev `78366cf9` (#1023). PR 12 vào dev chỉ mang mã kiểm thử và hướng dẫn. Mã sản phẩm trên dev chưa gồm 14 PR. Bản thử đóng băng trước cập nhật hiển thị hai cột của trình nhập PDF #1020.

| P0 | PR · SHA | P0 | PR · SHA |
| --- | --- | --- | --- |
| 01 | #954 · `352d107690` | 07 | #997 · `9c19beeaa4` |
| 02 | #958 · `9fdb2151ae` | 07a | #1001 · `395d08b3af` |
| 03 | #963 · `85dc940cb8` | 07b | #1005 · `ee7b771518` |
| 04 | #966 · `be9b58479f` | 08 | #1008 · `3b30f302b7` |
| 05 | #973 · `8ab043945b` | 09 | #1011 · `b1d1f14ddc` |
| 05a | #976 · `f03a056e82` | 10 | #1016 · `edb777be8f` |
| 06 | #990 · `c5cc701a51` | 11 | #1021 · `781f05197f` |

Chrome headless, local auth, SQLite và thư mục dataset tạm, không nạp dotenv. Frontend production bản thường và Stream V2 có cùng mã ứng dụng trên bản thử. Khi chạy cục bộ đã đổi cặp cổng UI/API sang 13142/18142 và 13144/18144. Dùng provider giả khi tác giả chủ động gọi AI. Các lượt tự viết dùng thư viện rỗng và hai chế độ chặn cả chữ lẫn ảnh. Đọc API chỉ để kiểm tra. Không tạo dữ liệu M01–03 bằng API.

## Lượt chạy từ dự án mới

| Cấu hình | Rộng | Khung viết tay | Cảnh chép hành động | Cảnh để trắng | Số PDF đã đọc | POST ngoài danh sách viết tay | Lượt provider |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tắt AI và Import | 1440 | Đạt | Đạt | Đạt | 6 | 0 | 0 |
| Tắt AI và Import | 320 | Đạt | Đạt | Đạt | 6 | 0 | 0 |
| Tắt AI và Import | 390 | Đạt | Đạt | Đạt | 6 | 0 | 0 |
| Ollama bị chặn, tắt Import | 1440 | Đạt | Đạt | Đạt | 4 | 0 | 0 |
| Ollama bị chặn, tắt Import | 320 | Đạt | Đạt | Đạt | 4 | 0 | 0 |
| Ollama bị chặn, tắt Import | 390 | Đạt | Đạt | Đạt | 4 | 0 | 0 |

Bảng chỉ tính M01–03 và X01. Mỗi lượt theo khung tạo hai cảnh, chọn A rồi B. Khi tắt AI còn tải lại A, khôi phục A và tải B từ lịch sử. Mỗi lượt từ cảnh đầu tải một PDF. Thêm ba PDF một cảnh ở M08. Tổng cộng 33 lượt tải, có cả bản tải lại. Pypdf so từng dòng, số trang, thứ tự, người nói, dấu tiếng Việt, tên phim trong metadata và việc để trống tên. Dữ liệu mẫu dùng câu “Mai lại ghé nhé.” ở A và “Mai ghé uống trà.” ở B.

Những lần chạy ban đầu dừng khi chưa mở phần chọn nguồn, chưa chọn cảnh, khi kết nối GET cũ bị đóng và khi menu 320 hoặc 390 px chưa sẵn sàng sau tải lại. Đã đợi đúng dự án và menu, bổ sung thao tác UI, tách kết nối GET, chạy lại các ca bị ảnh hưởng và giữ kiểm tra nội dung. Chạy lại cả bốn ca tắt AI ở 390 px trên thư viện mới, giữ riêng kết quả của hai cỡ trước. Fixture cộng dồn số lần gọi bị chặn, kể cả khi bên gọi bắt lỗi.

## Ma trận

Kết quả theo nhóm kết hợp UI, API và unit. Mỗi hàng nêu phép thử chính. Kiểm hành vi AI dùng phản hồi giả lập.

| ID | Kết quả | Bằng chứng và giới hạn |
| --- | --- | --- |
| M01 | Đạt | UI từ dự án mới, viết khung, tải lại trang, tự dàn hai cảnh, lưu và tải PDF A. Không mở Làm rõ, analysis rỗng. |
| M02 | Đạt | Bật chép hoặc bật rồi bỏ chọn. Kiểm một khối hoặc không có khối trước khi viết, so văn bản và tên trong PDF. |
| M03 | Đạt | Lặp cả ba lối vào với cấu hình Ollama và chốt chặn. Đếm cả POST sinh và nơi thực hiện yêu cầu. |
| M04 | Đạt | first-story-plan-adoption, viet-canh-dau, viet-tu-canh-dau và kiểm thử autosave, first-scene, opening-request. Kiểm IME, hủy, nhấp lặp, đọc sau mất phản hồi. |
| M05 | Đạt | tu-viet-thieu-truong, test_screenplay_selection và kiểm tra thiếu tên, diễn tiến, người nói. Lượt một cảnh chỉ có hành động xuất được. |
| M06 | Đạt | Sửa khung sau bàn giao, test_projects và test_duration_handoff kiểm thay ngôn ngữ, thời lượng và nguồn. Hai tab sửa cùng dự án, kiểm 409, chữ ở tab cũ và bản đã lưu. |
| M07 | Đạt | test_manual_writing_warnings kiểm điểm cắt, xác nhận cũ, dữ liệu hỏng, thời lượng và Writer. tu-viet-xac-nhan kiểm hủy bằng bàn phím. |
| M08 | Đạt | partial trên ba cỡ xác nhận đúng 1/2, chưa tạo script trước xác nhận, nhắc một cảnh khi đọc và PDF chỉ in một cảnh. API kiểm lỗi thứ hai. |
| M09 | Đạt | viet-tiep-canh-cuoi và test_append_screenplay. So ID, khối thoại, tiêu đề và hai PDF. Thêm cảnh thủ công và nhận đề xuất ở API. |
| M10 | Đạt | test_append_screenplay kiểm replay, đổi/xóa cảnh, xung đột. UI kiểm mất phản hồi, chặn thay bản khi thiếu trường và tách tạo bản trắng. |
| A01 | Đạt | first-story-plan-adoption và test_projects kiểm câu hỏi để mở, đề xuất riêng, giữ hoặc nhận và khôi phục khung. |
| A02 | Đạt | checkManualPlan gửi review hai lần trên khung chưa có analysis, nhận biết góp ý cũ. Không tạo khung mới ngầm. |
| A03 | Đạt | scene-suggestions kiểm sửa, bỏ, nhận, hoàn tác và mất phản hồi. test_scene_staging và test_scene_suggestions kiểm nhận một phần, chỉnh tay, kết quả muộn và phạm vi ngoài cảnh. |
| A04 | Đạt | dialogue-revision theo bố cục từng cỡ, kiểm xem trước, đổi đúng thoại, giữ người nói, nhận và hoàn tác. test_screenplay_revisions khóa undo sau sửa tay. |
| A05 | Đạt | test_screenplay_revisions kiểm cánh hoa, phủ định đổi kết, thêm cảnh, nhiều đích và yêu cầu chưa rõ. |
| A06 | Đạt | gop-y-tu-ban-doc kiểm đúng cảnh, xác nhận, đóng, chỉ đọc lịch sử và giữ lựa chọn PDF. |
| A07 | Đạt | tu-viet-sau-loi-gop-y, loi-gop-y-va-thu-lai, mat-phan-hoi-gop-y, test_stream_recovery. Bổ sung workspace-stop cho hủy, chạy đua và chuyển tab. |
| A08 | Đạt | test_draft_runs, test_draft_503_continue, test_draft_release_matrix và luồng tác giả kiểm nháp riêng, từ chối, revision, gọi lại sau lỗi. |
| A09 | Đạt | test_projects, test_critic_quoted_sources, test_gemini_feedback_references và test_critic_multiple_sources kiểm thẻ trống, 1–3 nguồn, mơ hồ, trùng, vượt giới hạn. test_screenplay_review chặn cảnh rỗng. |
| A10 | Đạt | test_restore_without_current_after_replan kiểm payload không trộn ý tưởng mới, Writer bị chặn trước provider, vẫn lưu và chọn PDF. UI kiểm xác nhận đúng cảnh. |
| X01 | Đạt | Tải A/B, chọn lại A, khôi phục A từ thư viện và tải lại B. Đối chiếu cả hai PDF bằng pypdf, kể cả khi đọc theo ID đã chọn sau khôi phục qua API. |
| X02 | Đạt | Đọc dự án cũ, câu hỏi, đề xuất và lịch sử trong first-story-plan-adoption, author-led-workflow và tour bảy bước. TXT/Fountain 1280/320/390 và PDF v2 1440/320/390 bằng dữ liệu tổng hợp. M01–03 tắt Import. |
| X03 | Đạt | So tên phim khác tên dự án và tên cảnh, tiêu đề trống, metadata và thứ tự. test_first_scene_titles_follow_the_frozen_source kiểm tải lại sau đổi tên. |
| X04 | Đạt | doi-thoi-luong-va-giu-ban-cu và test_restore_without_current_after_replan kiểm PDF cũ, version, lưu lại, ID lạ, revision cũ và mất phản hồi khôi phục. |

## Kết quả và giới hạn

- Trên bản tích hợp, 24 nhóm đạt, 0 trượt, 0 bị chặn và 0 chưa chạy ở phạm vi kỹ thuật trên. Backend đạt 427 và 167 bài chọn theo ma trận, gồm ba ca smoke mới. Lượt pytest toàn bộ đã dừng vì tải máy ở 3.480 đạt, 1 bỏ qua. Không cộng số này vào 594 và chưa xác nhận cả bộ trên bản tích hợp.
- Chrome đạt 21 lượt từ dự án mới và 26 kiểm tra chọn từ screenplay-mobile với FIRSTFRAME_QA_APPEND=1. Các bài autosave, first-scene, opening-request, continue-writing và stream-recovery chạy lại trên cùng SHA đều đạt. Đã thử thêm 9 lượt viết tay với frontend V2 và API chặn provider ở lần chạy riêng, không cộng vào bảng. Kiểm nhập và workspace-stop dùng bản build bật NEXT_PUBLIC_ASSISTANT_STREAM_V2, NEXT_PUBLIC_WORKSPACE_STREAM_V2, NEXT_PUBLIC_ENABLE_UI_LANGUAGE cùng cờ nhập TXT/PDF ở UI và API. Các cờ chỉ áp dụng tại máy thử.
- Dùng bản sao script cục bộ để đổi cổng, chọn cỡ, dự án thử và tăng thời gian chờ. A04 ban đầu tìm khung xem trước desktop trên mobile. Chạy lại bằng “Xem trong mạch cảnh” sau khi tải menu. Luồng author-led ban đầu nhận lỗi gợi ý còn bật từ bài trước, đạt sau khi trả fixture về trạng thái bình thường.
- Tour bảy bước đạt 67/67. CI chạy bài này và contextual-guide. Script riêng onboarding.browser.cjs cũ từng dừng ở câu chữ Làm rõ trên cả nền và bản tích hợp trước đó. Không tính script cũ là đạt.
- Kiểm tra riêng bộ đếm bằng cách gọi trực tiếp 11 hàm chặn trong tiến trình khác. Bắt được đủ sáu đường text và stream của ba provider, ảnh, tra model local, tạo nháp và hai sự kiện socket mô phỏng. Các lần kiểm tra bộ đếm này tách khỏi lượt viết tay.
- Riêng PR 12 trên dev đạt smoke API 3/3, typecheck, lint, 64 bộ test frontend và build. Lần đầu bài cách ly môi trường quá thời gian, chạy lại đủ chuỗi không thay mã và đạt. Xem [hướng dẫn chạy](plan.md).
- Chưa đánh giá chất lượng model thật, chi phí, pilot người mới hay staging. Chưa phát hành. Khi ghép chính thức, cần mang theo sửa xung đột, thử lại trên SHA đích, nhất là nhập PDF sau #1020 và các bước khôi phục.
