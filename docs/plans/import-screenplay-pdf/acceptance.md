# Nghiệm thu kỹ thuật nhập PDF

<a id="g1-p40-ae"></a>

**P40-3c1f4759-AE** · [Biên bản dẫn trong #1020](https://github.com/thomasMinh1995/firstframe-ai/blob/e21002cbe0b15b70b65565eaf70ac5b94f7c3832/docs/plans/import-screenplay-pdf/p41-p43.md) trên [staging `3c1f4759`](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53132266836). Số liệu dưới đây lấy từ biên bản, chưa đo lại trên #1019.

| A–E · 554 trang, 25.143 dòng | Cần duyệt | Trong đó bị chặn |
|---|---:|---:|
| Vừa nhập | 489 | 30 |
| Sau 9 lựa chọn mở đầu P39 và xử lý riêng B1924 | 479 | 20 |
| Sau khi duyệt thêm 4 cặp P40 | 471 | 20 |

Cả 20 chặn còn lại ở D. Tách lượt thử xác nhận vị trí khỏi ba mốc trên. Khi kiểm [P41 và P42](checklist.md#g1-p41-p43), giữ số đếm và vị trí cờ với cùng quyết định. A–E là bộ hồi quy. Chưa có hai lượt G1 cùng SHA hoặc bộ độc lập PDF3.

**G1 hiện hành · P38** · [Hồi quy #977](checklist.md#g1-p38) bắt buộc trong lượt trước tạo. Đối chiếu đủ ba cụm của D, giữ riêng xác nhận thứ tự và duyệt vai. Lượt toàn trình dùng mẫu tổng hợp trên cùng SHA có P38. Đổi SHA thì kiểm lại cả hai lượt. P39–P40 là cải tiến P1, đã vào dev. [Kiểm hành vi mới trên cùng SHA](checklist.md#g1-p39-p40-check). Giữ [489/30 trước thao tác](p38-p40.md#g1-p39-p40) riêng với 479/20 và 471/20 sau thao tác. Không dùng A–E thay bộ độc lập của PDF3.

**[Bổ sung sau P37](p35-p37.md#g1-p37)** · Trên staging P36, E và mẫu song ngữ dừng trước tạo dự án. P37 đã vào dev qua #956. A–E tại máy giữ 489 dòng phải duyệt và 30 chặn trước thao tác. Sau 10 lựa chọn mô phỏng còn 479 dòng trên cả bộ và 20 chặn đều ở D. Chưa đủ hai lượt theo [checklist P35–P37](checklist.md#g1-regression) trên cùng SHA staging. Giữ kết luận riêng cho PDF3, PDF5 và PDF6.

**[Đợt kiểm tiếp theo trên #948](../feature-film-screenwriting/g0-g1-96d16c6f.md#g1)** · 24 PDF đến SQLite v1. VI/EN/MIX dài đã lưu, mở lại và xuất đúng hai bản trong lần chạy thứ ba. Ba lần đo điều hướng gián đoạn, chưa có p95 mới. Giữ kết quả P16–P17 bên dưới theo đúng bản đo. Chưa đủ PDF1–PDF6 và hai lượt staging.

Nền P16 `a9429c9338c806f1583385b74866c6cfa09a44ee` và sửa lỗi P17. SHA đầy đủ trong PR. Chrome 159.0.8154.113 trên Apple M5, RAM 16 GiB, PDF.js 6.5.438, vni-win-1 và cấu trúc 2.0. Chưa đủ bằng chứng bật cho tác giả.

## Kết quả

| Phạm vi | Bằng chứng local | Kết luận |
|---|---|---|
| A1–A3 | 24 PDF P01, 8 mẫu mỗi nhóm Unicode, VNI, hỗn hợp. Kiểm văn bản, vai, tên, số trang và ranh giới lượt khi đọc. Chọn từng PDF bằng Chrome, đối chiếu lời và tên của 48 lượt trong 24 bản v1 từ API. | Đạt bộ tổng hợp. Đây là các biến thể của cùng nội dung. |
| A4 | Duyệt dòng, đổi mã, kiểm tiêu đề và ngôn ngữ, IME, hoàn tác, Hủy, Escape và bảo vệ sửa dở. Thử lỗi lưu dự án hiện tại trên luồng TXT dùng chung. | Đạt các ca đã liệt kê, chưa kiểm mọi kiểu chữ hoặc bố cục. |
| A5–A6 | Kiểm khác tài khoản, thay bản duyệt 409, hai lần nhấn, lỗi SQLite giữa giao dịch, mất phản hồi trước và sau ghi. Tải lại chỉ tra cứu nếu đã có dự án. | Đạt trên SQLite và tài khoản mô phỏng. Chưa thử Google thật. |
| A7 | Phim mẫu 115 trang, 115 cảnh, 4.255 dòng. Xác nhận, kiểm v1, dòng cuối và nguồn trang 115. Phiên riêng sửa cuối phim sau tắt cờ, xuất hai PDF và trích lại câu cuối. | Đạt trong môi trường tách biệt. Chưa đo qua proxy staging. |
| A8 | Biên DTO, bộ kiểm dự án dài, kiểm dòng, chữ, số khối, cảnh, dung lượng và tệp lỗi. Mẫu dài POST tối đa 662.006 byte trong ba lượt P16. | Không suy ra mọi tổ hợp cực đại đều vừa 8 MiB. |
| A9 | Tắt riêng cờ PDF rồi tắt cả hai, API chặn tạo mới nhưng còn đọc, sửa, xuất và tra cứu. Backup SQLite sang tệp mới, kiểm integrity, đối chiếu nguồn và bản viết. | Kiểm bằng cờ trên mã đọc được v2. Không quay lùi về server chỉ đọc v1. |

## Quan sát tại máy, không phát tán bản thảo

Tệp tham chiếu R1 được chọn cục bộ với mọi POST và kết nối ra ngoài bị chặn. UI liệt kê đủ 115 trang, gồm trang cuối. Không bấm tạo dự án. Thời gian một lượt sau sửa khoảng 0,89 giây tới màn duyệt. Không xuất nội dung hoặc tên tệp vào báo cáo.

- Đề xuất 94 cảnh và 858 lượt, trong đó 46 lượt bị đánh dấu. Hai cảnh đầu có lời thoại trong kiểm tra đầu vào. Không lấy dự đoán làm nhãn đúng.
- P16 báo 938 dòng cần xem. Tái hiện lỗi bỏ người nói khi có chỉ dẫn giữa một lượt. P17 giữ liên kết trong đúng lượt, không vượt cảnh. 143 dòng hết lỗi dựng lại và 381 dòng trắng vẫn giữ trong nguồn, không cần duyệt riêng. Trang không có lớp chữ vẫn phải xem.
- Còn 414 dòng cần kiểm tra, gồm 11 dòng bìa, 139 mã lề, 113 số trang và 151 dòng nội dung. Đây là số dòng, khác số lượt thoại. Chưa đo thời gian tác giả xử lý hết hoặc tỉ lệ sai. Cần giảm thao tác lặp mà vẫn cho người viết đối chiếu ngoại lệ.
- Chưa có hai người đánh dấu độc lập, chưa tính CER/F1 hoặc xác minh mọi trang sau nhập. Không có OCR. Đối chiếu hình gốc bằng trình đọc PDF riêng. Giao diện hiện chọn theo trang văn bản, chưa có lớp ảnh PDF phóng to hoặc nhập lại nhiều dòng trên một trang ảnh.

## Chạy lại

1. Dùng worktree riêng, không .env. Python 3.13, requirements-dev và Chrome/Playwright như CI. Đặt PDF_CASES thành đường dẫn tuyệt đối đến thư mục chưa tồn tại. Từ backend chạy `PYTHON_DOTENV_DISABLED=1 python -m scripts.pdf_import_corpus "$PDF_CASES"` và `python -m pytest -q tests/test_pdf*.py tests/test_long_screenplay*.py tests/test_screenplay_import*.py`.
2. Làm theo [quy trình fixture A1–A9](../import-screenplay/acceptance.md). Ngoài cờ v1, bật FIRSTFRAME_SCREENPLAY_PDF_IMPORT cho API và NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT khi build. Chỉ sử dụng API thử tại 127.0.0.1 cổng 8034, Next cổng 3034. Đặt PYTHON đến interpreter QA, TOUR_TEST_URL đến Next, NODE_PATH đến Playwright và FIRSTFRAME_QA_DIRECTORY đúng thư mục mới do fixture in. Kiểm PID, dừng nếu cổng bận.
3. Từ frontend, chạy `node tests/pdf-reader.browser.cjs`, `node tests/pdf-import.browser.cjs`, `PDF_NAV_RUNS=20 node tests/pdf-navigation.browser.cjs`, `node tests/pdf-acceptance.browser.cjs`, `node tests/pdf-confirm.browser.cjs`, `node tests/pdf-recovery.browser.cjs`. Dùng corpus tổng hợp riêng, tuyệt đối không đưa PDF thật vào PDF_CASES.
4. Chạy lại các lệnh hồi quy TXT/Fountain và mobile trong tài liệu A1–A9. Dừng server QA do phiên này khởi động. Khi tắt cờ, kiểm lại tài khoản sở hữu và tra cứu trước khi gửi lại. Không xóa nguồn hoặc phiên bản đã lưu.
5. Nếu thiếu trang, sai người nói không báo, mất bản sửa hay có POST trước xác nhận, dừng mở rộng. Giữ nguyên DB, tắt cờ PDF và kiểm GET, sửa, xuất, tải lại v1. Chỉ khôi phục backup đã thử sang DB tách biệt rồi đối chiếu trước khi quyết định chuyển đổi.

## Phần còn mở

Xem [checklist](checklist.md) và kết quả hiệu năng P15 trong [plan](plan.md). Đo bộ nhớ đỉnh, tải qua proxy, tài liệu có chữ ẩn, trang trộn ảnh và chữ, bố cục nhiều cột, giao diện trên điện thoại thật và thiết bị 8 GiB. Xác nhận quyền trước thử với năm tác giả. Chưa triển khai thử nghiệm người dùng hoặc thay đổi biến môi trường từ xa.
