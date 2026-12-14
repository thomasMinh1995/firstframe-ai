# Đưa ô nhập Chất liệu lên sớm trên mobile

- Loại `fix`. [Issue #412](https://github.com/thomasMinh1995/firstframe-ai/issues/412) tập trung vào hai điểm quan sát được trên staging.
- Nhánh `fix/workspace-mobile-material-layout` → `dev`. Baseline `5227e9c82aed1ea1d915112c67626624318bf832`. Một PR độc lập, dự toán 180 dòng thêm + xóa, giới hạn 499 dòng. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Mở dự án đã lưu ở bước **Chất liệu** sau khi vào Workspace bằng Google. Ở 320 × 740 px, nhãn và trọn dòng đầu của ô ý tưởng nằm trong màn hình đầu. Điều chỉnh vị trí gợi ý ở màn hẹp trong CSS của bước này, dùng lại nhãn và mô tả của trường.
2. Ở 390 × 844 px, câu gợi ý **Bước tiếp theo** giữ cụm “đời sống.” trên một dòng. Dùng nội dung hiện có trong `WorkspaceTools.tsx` và tiêu chí bố cục của [DESIGN.md](../../../DESIGN.md). Dùng các quy ước khoảng cách responsive từ [Bootstrap](https://getbootstrap.com/docs/5.3/utilities/spacing/) trong CSS hiện có của Workspace.
3. Ở cả hai độ rộng, trang vừa ngang, Tab tới nút và ô nhập có focus nhìn thấy, Enter và thao tác chạm mở đúng bước **Làm rõ** khi dự án đã có phân tích. Ô mới có thể nhập ngay và dùng nút **Cùng làm rõ ý tưởng** theo điều kiện hiện hành. Trạng thái đang xử lý hoặc chưa lưu tiếp tục có thông báo và hành động cạnh phần liên quan.

## Cách kiểm

1. RED rồi GREEN qua `NODE_PATH=<playwright> AUTH_TEST_URL=http://127.0.0.1:3049 node tests/authentication.browser.cjs` từ `frontend/`. Chrome dùng SDK Google và dự án mẫu đã lưu từ fixture của suite. Kiểm vị trí của nhãn và dòng đầu ở 320 × 740, dòng ngắt ở 390 × 844, tràn ngang và đường thao tác. Build dùng biến QA công khai và mọi yêu cầu API của suite được thay bằng fixture trong trình duyệt.
2. Chạy suite mobile kịch bản theo workflow với SQLite QA tạm. Kiểm thêm chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
3. Đối chiếu ảnh ở hai độ rộng và màu chữ, nút, focus trên nền của Workspace. Chạy `git diff --check origin/dev...HEAD` và kiểm số dòng thêm + xóa. Tự review diff trên GitHub rồi theo dõi CI theo đúng SHA head.

## Kết quả

- RED ở `5227e9c`, sau khi fixture nạp dự án đã có phân tích. Ô nhập ở y=779,5 px và dòng đầu kết thúc ở y=821,3 px tại 320 × 740. Chrome đo “đời sống.” trải trên hai dòng ở 390 × 844.
- Browser CI trên `2e1b42e` ghi nhận dòng đầu kết thúc ở y=743,0 px tại 320 × 740 trên Chrome Linux. Thu gọn thêm khoảng đệm và khoảng cách của cụm công cụ Chất liệu đến 360 px. [Kết quả lần kiểm đầu](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49209965552/job/151387129368)
- GREEN cục bộ sau khi thu gọn, với cùng các kỳ vọng. Ở 320 × 740, ô nhập bắt đầu tại y=663,2 px và dòng đầu kết thúc ở y=705,0 px. Ở 390 × 844, “đời sống.” nằm trên một dòng. Hai khung đều vừa ngang.
- Chrome kiểm Tab tới **Xem các lựa chọn ở Làm rõ** rồi tới ô **Chất liệu**, cùng viền focus thấy được. Enter chuyển bước và đưa focus tới tiêu đề **Làm rõ**. Chạm mở được bước, quay lại và nhập thêm vào ô.
- Chữ mô tả trên nền thẻ đạt 6,46:1. Chữ trên nút chính đạt 7,42:1. Chữ trong ô nhập đạt 12,91:1. Viền focus xanh tương phản 6,76:1 trên nền thẻ và 7,36:1 trên nền ô nhập.
- Chuỗi frontend đạt, gồm 37 suite. Bộ browser kịch bản đạt 48/48 ở 320 và 390 px với fixture SQLite mới trên loopback.
