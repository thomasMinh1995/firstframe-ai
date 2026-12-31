# Master Plan FirstFrame × Mực · G0–G8

**Chốt Master Plan G0–G8 ngày 31/12/2026** · Mốc đối chiếu ngày 31/12/2026 tại [dev a28ed08c](https://github.com/thomasMinh1995/firstframe-ai/commit/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241). Giữ phạm vi đã duyệt ngày 30/12, cách đo P31 và ngưỡng PDF3. #929 và #930 đã qua staging. Checks và Mobile của #931 đã đạt. Lượt [staging #931](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314361) trên `846e7872` đã thành công, gồm kiểm tra Compose, triển khai và kiểm tra HTTPS. Trên `cdb03310`, [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067311), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067343) và [staging #932](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067273) đều đạt, gồm [Compose](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067273/job/163837766931), [triển khai và kiểm HTTPS](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067273/job/163838475903). Đã tích hợp 5/5 bước phục hồi 503 và P34. Giữ cờ tự nối và nhập PDF mặc định tắt. G0 và G1 còn chờ nghiệm thu. Tách ca thiếu nguồn phụ của #929 khỏi góp ý ba nguồn của #927. U5a và U5b dùng cơ chế tự lưu hiện hành của FirstFrame. Giữ nguyên phân quyền tác giả, FirstFrame và Mực cùng thứ tự phụ thuộc. Trạng thái từng giai đoạn cập nhật theo bằng chứng mới. Việc chốt kế hoạch không cấp quyền phát hành hoặc gọi model.

| Luồng | Đã xác minh | Việc tiếp theo |
|---|---|---|
| G0 · Chưa đạt | [#925](https://github.com/thomasMinh1995/firstframe-ai/pull/925) đã qua staging. Ca 02 riêng trên #925 khớp 18/18 khối PDF nhưng Critic báo `invalid_card`, v1 chỉ đạt 8/9 mốc. | Critic ba nguồn [#927](https://github.com/thomasMinh1995/firstframe-ai/pull/927) đã qua kiểm ngoại tuyến và triển khai lên staging. [#929](https://github.com/thomasMinh1995/firstframe-ai/pull/929) đã qua staging với bản sửa thiếu nguồn phụ. [#931](https://github.com/thomasMinh1995/firstframe-ai/pull/931) đã qua staging. Ca 04–06 mới có kết quả phát lại ngoại tuyến. Còn kiểm góp ý mới, `2/action-2` và phục hồi sau 503. Đã tích hợp đến #938. Cờ tự nối mặc định tắt, kiểm bằng provider giả. G0 vẫn cần 6/6 ca mới đạt v1 trên cùng SHA. |
| G1 · Chặn mở thử | P27 đã tích hợp. P29 xử lý sai vai khi đổi khổ. [#926](https://github.com/thomasMinh1995/firstframe-ai/pull/926) đã vào [dev e13d91c3](https://github.com/thomasMinh1995/firstframe-ai/commit/e13d91c3fd4547146e8d90837d1908917beb68dd). [Staging #926](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52894399446/job/163754596786) thành công. P29 đạt 4/4 mẫu tại máy. P30 [#928](https://github.com/thomasMinh1995/firstframe-ai/pull/928) đã vào [dev f67ebf25](https://github.com/thomasMinh1995/firstframe-ai/commit/f67ebf25283139fc1cee6516381ed00dab1c7164). P31 [#930](https://github.com/thomasMinh1995/firstframe-ai/pull/930) đã vào [dev 9af545cf](https://github.com/thomasMinh1995/firstframe-ai/commit/9af545cf3f6c0ceed5268a978b057b1083545f5b). P30 và P31 đều đã lên staging. P32 ([#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932)) đã vào [dev cdb03310](https://github.com/thomasMinh1995/firstframe-ai/commit/cdb033107b21cbccf2e0ec253fc9964b39dc8d5d). | Theo P29–P31, kiểm lại đổi khổ, chữ xoay, ngắt trang và an toàn P32 cùng hồi quy P33–P34 trên cùng SHA staging có #939. P34 tại máy còn 511 dòng, giảm 87,5% so với P19. Đạt 5/5 phim. Đây là kết quả hồi quy. Còn thiếu tập phim độc lập. Giữ #894 mở. |
| G2 · Chưa mở | #874 đã đóng. [A1–A9](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md#L69) có kết quả hồi quy trên bản sao. | Chờ G0 và xác nhận A1–A9 trên SHA nghiệm thu. TXT/Fountain độc lập với G1. PDF dài cần G1 và hồi quy G2. |

**Định hướng đã chốt** — Giữ luồng phim ngắn cho người mới. Mở rộng trước cho người đã có bản thảo dài và muốn sửa một cảnh mà vẫn giữ được ý nghĩa của các cảnh khác. Giữ Gemini Flash-Lite làm đối chứng. Đo riêng lợi ích của ngữ cảnh và của model trước khi cân nhắc Claude.

**Ca đích** — Tác giả nhập một phim, sửa chi tiết ở cảnh 3, tìm được cảnh 80 sử dụng chi tiết đó dưới tên khác, xem ai biết bí mật ở thời điểm ấy và thử sửa một câu. Khi từ chối, cả hai cảnh giữ nguyên. Khi nhận, chỉ câu đã xem đổi. Mở lại dự án vẫn đọc, so và xuất riêng được bản nhập và bản mới. Thử lại với AI tắt cho mọi bước thủ công.

**Ca tiếp tục công việc** — Mở lại danh sách 10 cảnh. Ba cảnh đã duyệt nguyên đề xuất, hai cảnh đã sửa rồi duyệt, hai cảnh được xác nhận **Có chủ ý** và ba cảnh để sau. Nếu nguồn vẫn hợp lệ, FirstFrame hiện **Còn 3**, giữ riêng các quyết định trước đó. Mực chỉ dẫn tới phần còn mở khi được gọi. Sửa nháp chưa duyệt vẫn tính là việc còn mở.

**Quyết định cần giữ** — G0 chưa đạt. G1 cần kiểm lại P29–P31, an toàn P32, hồi quy P33–P34, toàn trình trên cùng SHA staging và đủ PDF1–PDF6. Kết quả P31–P34 trên A–E chỉ dùng hồi quy. Chỉ mở G2 sau G0 và xác nhận A1–A9 của TXT/Fountain (#874). Bản thử FirstFrame × Mực chứng minh được cách tương tác trên bốn cảnh. Bốn rủi ro R1–R4 trong ma trận nghiệm thu cần được kiểm lại ở ứng dụng chính. Không chuyển nguyên cơ chế lưu hay giới hạn bốn cảnh từ demo vào sản phẩm.

### Ai quyết định điều gì?

| Chủ thể | Được làm | Giới hạn |
|---|---|---|
| Tác giả | Viết, quản lý việc cá nhân, xác nhận ngoại lệ, đặt phạm vi, khóa, đổi ý, sửa đề xuất, duyệt từng thay đổi và quên mẫu | Chỉ thao tác xác nhận cụ thể mới thay đổi kịch bản hoặc quyết định đã lưu. |
| FirstFrame | Quản lý dự án, phiên bản, checklist, Story Memory, ngữ cảnh, chọn model, phân tích và đề xuất | Mọi nhận định phải truy được nguồn. Mọi lệnh ghi kiểm tra quyền, phiên bản và khóa ở máy chủ. |
| Mực | Giải thích thao tác, chỉ đúng vị trí, làm mẫu trên dữ liệu cách ly | Chỉ đọc trạng thái giao diện và mã đích được phép. Không gọi model riêng, sửa câu, duyệt thay, tự tạo việc hay suy ra ý đồ. |

**Một đường xử lý** — Workspace gửi tác vụ và định danh nguồn cho lớp quản lý ngữ cảnh chung của FirstFrame. Lớp này chọn quyết định, cảnh và dữ kiện được phép theo phiên bản, rồi chuyển yêu cầu qua bộ định tuyến theo công đoạn hiện có. Kết quả trở về dưới dạng đề xuất có nguồn. Mực nhận vị trí để hướng dẫn khi người dùng cho phép. Viết tay, so sánh, đọc bộ nhớ và điều hướng vẫn dùng được khi tắt AI.

## 1. Thứ tự thực hiện

P0 bảo vệ bản thảo và tính đúng đắn, P1 giúp biên tập câu chuyện, P2 chỉ mở rộng khi đã có bằng chứng. Ưu tiên trong bảng áp dụng cho lộ trình này. Các issue giữ nguyên nhãn và phạm vi hiện tại.

| Giai đoạn | Phụ thuộc | Bàn giao cho tác giả | Quyết định qua bước |
|---|---|---|---|
| G0 · P0 · Phim ngắn | Làm ngay | Từ ý tưởng đến PDF, góp ý đúng nguồn, có thể phục hồi an toàn | Nghiệm thu chung #353, #725, #356 |
| G1 · P0 · Nhập và biên tập PDF Việt, Anh và trộn | Độc lập với G0. Theo [P19–P28](../import-screenplay-pdf/p19-p28.md) và P29–P31 | Duyệt đúng cảnh và người nói, lưu, mở lại, xuất đúng bản khi tắt AI | P27 cần kiểm lại P29–P31, an toàn P32, hồi quy P33–P34 và toàn trình trên cùng SHA staging có #939, đạt PDF1–PDF6. Xét riêng pilot, P28 và mục tiêu giảm 80% |
| G2 · P0 · Phiên bản và nguồn | G0 đạt và xác nhận A1–A9 của #874 | So bản → xem ý đồ → tìm nơi liên quan → checklist chỉ đọc | C1–C6 → M1–M4 → I1–I4, K1–K2 phần đọc. Không đợi G1 trên TXT/Fountain |
| G2 · P1 · Checklist cá nhân | Sau checklist chỉ đọc, độc lập với G3 và Character Bible | Tạo việc, đánh dấu xong, mở lại và tiếp tục sau khi tải lại | R1, K1a–K1b và K2. Tắt AI và Mực vẫn dùng được |
| G3 · P1 · Nhân vật, sự kiện và khóa | G2 phần đọc và bằng chứng tìm theo chữ chưa đủ | Gắn nhân vật, thời gian, bí mật, quan hệ và phạm vi khóa | T1–T5, R3 và M5–M9. Bảo vệ khóa là điều kiện bắt buộc trước khi ghi quyết định truyện. Phim dài cần G1 và hồi quy G2 |
| G4a · P1 · Context Manager | G3, bộ đối chứng đã khóa. PDF v2 có [điều kiện riêng](#pdf-v2-ai) | Dùng đúng quyết định và nguồn cho từng tác vụ | T6–T7, R2 và đối chứng A/D theo tác vụ. Không chờ K3 |
| G4b · P1 · Phân tích ảnh hưởng ngữ nghĩa | G4a đạt cho tác vụ phân tích, có ca G2 bỏ sót đã gắn nhãn | Gợi ý thêm cảnh cần xem kèm căn cứ | R2 trên đường phân tích và K3. Nếu chưa đạt, giữ tìm trực tiếp G2 |
| G5 · P1/P2 · Rà soát và biên tập | G4a cho đề xuất AI. Chỉ cần G4b khi dùng kết quả ngữ nghĩa. Bản đọc thủ công chỉ cần G3 | Sửa, duyệt từng câu qua nhiều cảnh, xác nhận ngoại lệ và hoàn tác. Giữ các công cụ nghệ thuật | T8–T11, K4a–K4h và kiểm lại R1–R3 trên mọi đường ghi |
| G6 · P2 · Model và phát hành | Đối chứng Gemini theo #355 sau G0 và bước 10 của #353. Thử Claude sau khi khóa G4a | Chọn cấu hình theo công đoạn, thử có giám sát | Đạt T12, kiểm độc lập, phục hồi và quyết định phát hành riêng |
| G7 · P1 · Hồ sơ sáng tác | G5 đã có duyệt từng câu. Dùng cấu hình đã được chấp thuận theo G6 khi thử model thật | Học có lựa chọn, xem căn cứ, sửa, bỏ và quên | R1, R4, H1–H5 và thời hạn dữ liệu. Bật riêng cho từng dự án khi đạt |
| G8 · P1/P2 · Mực | G8a từ G2 phần đọc và tour nền. G8b theo từng đích đã đạt, gồm U5a và U5b cho góp ý ba nguồn. G8c cần bằng chứng thử người dùng | Chỉ dẫn, tour thích ứng, di chuyển, minh họa và nhắc có giới hạn | U1–U6 theo bảy bước. Tắt Mực vẫn làm được toàn bộ tác vụ |

**Nếu chỉ có một kỹ sư** — Xác minh phiên bản và điều kiện dịch vụ cho G0 trước. Trong khi chờ, kiểm lại P29–P31, an toàn P32 và hồi quy P33–P34 trên cùng bản staging có #939. Chuẩn bị hai phim độc lập VI và EN cùng hai người chấm. Giữ hồi quy P01–P27. Khi G0 và A1–A9 của #874 đạt, bắt đầu G2 trên TXT/Fountain. Chỉ mở rộng G2 sang PDF dài sau khi G1 đạt. G8a có thể chạy song song với G3 sau G2 phần đọc và tour nền nếu có người phụ trách riêng.

**Tài liệu đi cùng** — Ma trận nghiệm thu và phiếu quyết định giữ T1–T12 và bổ sung điều kiện riêng cho AI trên PDF v2, M5–M9, R1–R4, K1–K4, H1–H5, U1–U6. Mã G biểu thị phụ thuộc sản phẩm, P01–P34 là mã công việc của riêng #894. Thứ tự thực hiện theo phụ thuộc ở mục 4. Các ngưỡng bổ sung phải chốt trước khi đo.

<a id="preserve-local"></a>

### Bảo toàn tài liệu trước khi đồng bộ Git

**Lần đầu ngày 30/12/2026** — `dev` từ `a2de0ba4` lên `45c5ccb7` (25 commit). `main` giữ `180612ad`. Trước khi đồng bộ có 19 tệp đã sửa và 38 tệp chưa theo dõi. Đã lưu bản gốc, danh sách và mã băm trước khi đối chiếu trên worktree sạch. Giữ thay đổi local tách khỏi lịch sử hai nhánh.

**Sau #921 cùng ngày** — `dev` từ `45c5ccb7` lên `015042d1` (1 commit), `main` giữ `180612ad`. Đã sao lưu 20 tệp sửa và 37 tệp chưa theo dõi. Chỉ hai tệp `plan.md` và `p19-p28.md` trong `import-screenplay-pdf` trùng đường dẫn. Đã đối chiếu ba phiên bản và giữ nguyên phần bổ sung của #921.

**Sau #922 cùng ngày** — `dev` tiến thêm một commit từ `015042d1` lên `0029bc3e`. Giữ mục 08 mới trong `verify-story-to-pdf-p0/plan.md` cùng phần G0 local. `main` vẫn ở `180612ad`. Lưu riêng kế hoạch và biên bản trên nhánh local `docs/firstframe-muc-p27`, tách khỏi code, demo và CI.

**Sau #923 ngày 30/12/2026** — `dev` từ `0029bc3e` lên `9feca6dc`. `main` giữ `180612ad`. Sao lưu 20 tệp sửa và 37 tệp chưa theo dõi. Tệp trùng `import-screenplay-pdf/plan.md` giữ cả phần đầu local và mục P27 trên dev. Giữ nguyên báo cáo P27 của PR.

**Sau #924 ngày 30/12/2026** — `dev` tiến một commit từ `9feca6dc` lên `cb77229f`. `main` giữ `180612ad`. Bản sao trước đồng bộ gồm 20 tệp sửa và 38 tệp chưa theo dõi, kể cả kế hoạch P29–P31. Đã ghép riêng `verify-story-to-pdf-p0/plan.md`, giữ mục 09 từ dev và phần G0 local.

**Sau #925 ngày 31/12/2026** — `dev` từ `cb77229f` lên `91f6fecb`. `main` giữ `180612ad`. Đã sao lưu 21 tệp sửa và 39 tệp chưa theo dõi. Giữ mục 10 từ dev, biên bản PR 9 và phần G0 local.

**Sau #926 ngày 31/12/2026** — `dev` từ `91f6fecb` lên `e13d91c3`. `main` giữ `180612ad`. Trước khi đồng bộ đã sao lưu 21 tệp sửa và 39 tệp chưa theo dõi. Giữ phần local, ghép thêm mục P29 của dev vào kế hoạch nhập PDF và giữ tệp mô tả PR 29.

**Sau #927 ngày 31/12/2026** — `dev` từ `e13d91c3` lên `877663b7`. `main` giữ `180612ad`. Sao lưu 21 tệp sửa và 39 tệp chưa theo dõi. Ghép mục 11 vào kế hoạch G0, giữ nguyên phần local và tệp mô tả PR 10. Bổ sung U5 ba nguồn vào tiêu chí G8b.

**Sau #928 ngày 31/12/2026** — `dev` từ `877663b7` lên `f67ebf25`. `main` giữ `180612ad`. Sao lưu 21 tệp sửa và 39 tệp chưa theo dõi. Giữ phần local cùng cập nhật P29, mục P30 và tệp mô tả PR 30 từ dev. Tách U5a và U5b theo hiệu lực của góp ý.

**Sau #929 ngày 31/12/2026** — `dev` từ `f67ebf25` lên `07c3cb24`. `main` giữ `180612ad`. Sao lưu 23 tệp sửa và 39 tệp chưa theo dõi. Ghép mục 12 của G0, giữ nội dung local và mô tả PR 11 từ dev.

**Sau #930 ngày 31/12/2026** — `dev` từ `07c3cb24` lên `9af545cf`. `main` giữ `180612ad`. Sao lưu 23 tệp sửa và 39 tệp chưa theo dõi. Ghép phần cập nhật #928, mục P31 và bảng kết quả vào kế hoạch nhập PDF. Giữ nguyên nội dung local và mô tả PR 31 từ dev.

**Sau #931 ngày 31/12/2026** — `dev` từ `9af545cf` lên `846e7872`, `main` giữ `180612ad`. Bản sao trước đồng bộ gồm 23 tệp sửa và 41 tệp chưa theo dõi. Đã đối chiếu ba bản kế hoạch G0, giữ phần local cùng mục 13 và `pr-12-body.md`. Hai tệp P32 tại máy khớp `ef4774b7`.

**Sau #932 ngày 31/12/2026** — `dev` từ `846e7872` lên `cdb03310`, `main` giữ `180612ad`. Đã sao lưu 23 tệp sửa và 41 tệp chưa theo dõi. Hai tệp P32 trùng từng byte với bản tích hợp, nay được Git theo dõi. Còn 39 tệp chưa theo dõi. Giữ nguyên phần lịch sử PDF và các thay đổi local.

**Sau #933 ngày 31/12/2026** — `dev` đã chuyển từ `cdb03310` sang `d108643b`, `main` giữ `180612ad`. Git đã theo dõi cả sáu tệp `ai-reliability-recovery`. So với bản sao trước tích hợp, năm mô tả PR trùng từng byte. Giữ bản kế hoạch đã tích hợp và lưu riêng bản local cũ, gồm các liên kết đến `staging-4abdf1d2.md` và `next-p0.md`. Lúc bắt đầu đối chiếu có 24 tệp sửa, 39 tệp chưa theo dõi.

**Sau #939 ngày 31/12/2026** — Đồng bộ `dev` từ `8df6d15a` lên `a28ed08c` qua năm commit. `main` giữ `180612ad`. Bản sao trước ghép có 39 tệp sửa và 65 tệp chưa theo dõi. Ba tệp trùng thay đổi là `plan.md`, `checklist.md` và `p32-p34.md` trong thư mục nhập PDF. Giữ cả tài liệu trên dev, tiêu chí G1 local, số liệu và dự báo lịch sử.

1. Ghi lại hai SHA, kiểm kê tệp đã sửa, đã đưa vào vùng chờ commit và chưa được Git theo dõi. Giữ cây đang làm nguyên trạng. Sao lưu riêng tài liệu và biên bản được phép, kiểm danh sách và mã băm trước khi thay đổi. Diff Git không bao gồm tệp chưa theo dõi.
2. Dùng worktree sạch theo SHA đích để đối chiếu từng phần. Năm đường dẫn cùng thay đổi ở lần đầu gồm `docs/plans/import-screenplay-pdf/plan.md`, `docs/plans/import-screenplay-pdf/p19-p28.md`, `docs/plans/verify-story-to-pdf-p0/plan.md`, `frontend/app/ScreenplayEditor.tsx` và `.github/workflows/checks.yml`. Kiểm kê lại khi SHA đổi. Giữ lịch sử và bằng chứng trên dev, ghép riêng phần kế hoạch local. Không chép đè cả tệp. Tách hai tệp tour và CI khỏi thay đổi tài liệu.
3. So lại diff, liên kết, tiêu chí G0/G1 và các tệp chưa theo dõi với bản lưu. Nếu mất mục, lệch phiên bản hoặc chưa phân xử được hai bản, dừng ghép và đối chiếu từ bản lưu. Giữ các thay đổi gốc đến khi xác minh đủ. Không đưa bản thảo, trace hoặc dữ liệu riêng vào Git.

<a id="docs-handoff"></a>

### Bàn giao tài liệu theo từng PR

Giữ bản gốc `docs/firstframe-muc-p27` tại `f073ed99` để đối chiếu. Bản này có 1.783 dòng thêm và 14 dòng xóa. Bốn commit đầu còn liên kết sang tệp bổ sung về sau. Bàn giao năm nhánh nền trong bảng, tiếp theo là phần bổ sung P31 rồi mới nối liên kết. Năm nhánh nền xuất phát từ `dev 0029bc3e`, mỗi nhánh sở hữu một nhóm tệp riêng và có thể kiểm độc lập. Tại thời điểm chốt bản local, chưa mở PR tài liệu. Khi ghép với dev hiện tại, giữ nguyên P27, P29–P31, bảng kết quả theo phim và các mục G0 đã tích hợp, kể cả mục 13.

| Nhánh local | Phạm vi | Dòng thêm + xóa | Kiểm riêng |
|---|---|---:|---|
| `docs/ff-g0-history` | Biên bản G0 trước #917 · Refs #353, #356 | 395 | Đúng mốc, tách lỗi dịch vụ và chất lượng |
| `docs/ff-g0-readiness` | Điều kiện chạy lại và dung lượng · Refs #353, #725, #356 | 410 | Giữ mục 08–13 và yêu cầu sáu ca mới |
| `docs/ff-muc-guidance` | Story Memory, hồ sơ sáng tác, tour và Mực | 496 | Quyền tác giả, khóa, quên mẫu, thao tác thủ công và U5 ba nguồn |
| `docs/ff-p27-acceptance` | PDF và phiếu nghiệm thu · Refs #894 | 499 | Kiểm P26/P25, P27, P29–P31, checklist PDF3 và nguồn G4a |
| `docs/ff-muc-master` | Master Plan G0–G8 | 396 | Mốc Git, điều kiện chuyển bước và quyền phát hành |

**Sau năm nhánh nền · `docs/ff-p31-comparison`** — Chờ `docs/ff-p27-acceptance` vào `dev`. Trên nhánh sạch từ `dev` mới, kiểm và áp dụng riêng bản vá từ `git diff docs/ff-p27-acceptance docs/ff-p31-comparison`. So trực tiếp hai đầu nhánh để loại phần dời lịch sử PDF đã có ở cả hai. Chênh lệch hiện tại là 93 dòng thêm + xóa, gồm 32 dòng của hai bảng tại `956447d9` và phần cập nhật điều kiện G1 trong năm tệp. Đối chiếu cả mục P29–P31 trong kế hoạch nhập PDF. Tính lại trước khi mở PR. Không dùng diff ba chấm hoặc áp dụng lại cả nhánh sau khi squash.

**Bàn giao P32 · [#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932)** — Giữ dòng P32 ở đầu `import-screenplay-pdf/plan.md`. Phần lịch sử P19–P31 của nhánh nghiệm thu nằm cuối mục 1. Áp dụng thử trên hai nền, trước và sau P32, rồi so kết quả. Đã kiểm trên `846e7872` và `ef4774b7` bằng chỉ mục Git tạm. Hai thứ tự cho cùng nội dung. Mỗi phần phải xuất hiện đúng một lần và giữ nguyên các mục đã tích hợp trên `dev`.

Đã tích hợp [p32-p34.md](https://github.com/thomasMinh1995/firstframe-ai/blob/ef4774b76882221055b7c2c55486e2419c642ef7/docs/plans/import-screenplay-pdf/p32-p34.md) và [pr-32-body.md](https://github.com/thomasMinh1995/firstframe-ai/blob/ef4774b76882221055b7c2c55486e2419c642ef7/docs/plans/import-screenplay-pdf/pr-32-body.md) cùng #932. Bản `ef4774b7` và `cdb03310` có nội dung giống nhau. Kiểm cả hai liên kết tương đối trên checkout sạch. Trên nền cũ, dùng liên kết ghim theo SHA. Trên nền đã có #932, kiểm thêm hai tệp này ngoài 28 tệp kế hoạch. Nhánh `docs/ff-p32-status` và bản vá cho `a94b698f` chỉ để đối chiếu lịch sử. Không áp dụng lại trên nền P34.

**Bàn giao trên #939** — Dùng `docs/ff-p34-handoff` từ `a28ed08c` cho đầu kế hoạch PDF, `p32-p34.md` và kế hoạch phục hồi 503. Phần bổ sung P31 giữ điều kiện G1 trong checklist. Khi ghép, giữ năm dòng đo P33–P34 của dev. Kiểm hai thứ tự áp dụng bằng chỉ mục tạm, đối chiếu bảng dự báo với kết quả thực đo và kiểm lại liên kết. Nếu nền đổi, so ba bản trước khi áp dụng. Không đưa mã nguồn vào nhánh tài liệu.

**Liên kết giữa các nhóm** — Từng nhánh giữ nhãn đọc được cho đích chưa có trên nền. Khi cả năm phần nền và phần bổ sung P31 đã vào `dev`, tạo nhánh từ SHA mới và áp dụng riêng thay đổi cuối của `docs/ff-muc-links` (194 dòng thêm + xóa trên bản ghép thử). Chỉ nối lại liên kết và sửa hai đường dẫn của PR 23 và PR 26, giữ nguyên nội dung. Đây là bản ghép local để đối chiếu. Không mở PR từ toàn bộ nhánh ghép. Nếu đích đổi tên hoặc chưa có, giữ nhãn và xử lý trước khi mở PR liên kết.

**Giới hạn nhánh nghiệm thu** — `docs/ff-p27-acceptance` đã đủ 499 dòng. Giữ chi tiết ca 02 trong `docs/ff-g0-readiness` và chỉ cập nhật kết luận trong các dòng sẵn có của phiếu nghiệm thu. Nếu phần bổ sung vượt 499 dòng, tách thành PR tài liệu có thể kiểm độc lập. Khi phụ thuộc nội dung vừa thêm, chờ phần trước vào dev rồi tính lại từ nền mới. Giữ đầy đủ bằng chứng và tiêu chí.

**Trước mỗi PR** — Kiểm lại SHA, phạm vi và issue phù hợp. Chạy `git diff --check origin/dev...HEAD`, `git diff --numstat origin/dev...HEAD` và kiểm đường dẫn, tiêu đề đích, bảng trên checkout sạch. Yêu cầu không có liên kết hỏng, chỉ có Markdown đúng phạm vi, tổng dòng thêm và xóa ≤ 499 kể cả khi nền thay đổi. Đối chiếu 26 tệp kế hoạch và 2 tệp mô tả PR sau khi nối liên kết. Kiểm cả checklist nhập PDF và đường dẫn tương đối tới `p19-p28.md` trong `pr-23-body.md` và `pr-26-body.md`. Sau khi bỏ định dạng liên kết, so nội dung PDF với `docs/ff-p31-comparison`. Hai bảng trong `acceptance.md` và `p19-p28.md` phải giống nhau, giữ số liệu P27 và cùng yêu cầu kiểm lại P29–P31, an toàn P32 và hồi quy P33–P34 trên cùng SHA staging có #939. Không đưa code, dữ liệu thử hoặc thay đổi local khác vào PR.

### Danh sách bắt đầu khi được giao triển khai

- [x] **QA · G0 ngoại tuyến #917** — Bản 31d7c038 đã phát lại hai tình huống của ca 01. Đạt 16/16 ca hồi quy. Lỗi HTTP 503 vẫn cần theo dõi riêng.
- [x] **Vận hành · G0/G1** — Sau #919 còn 5,84 GiB tại lần đo. [staging #920](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52720594613/job/163165872674) đã thành công. Đo lại theo gói thực tế trước mỗi lần triển khai.
- [x] **G0 · Tích hợp** — [#924](https://github.com/thomasMinh1995/firstframe-ai/pull/924) đã vào [dev cb77229f](https://github.com/thomasMinh1995/firstframe-ai/commit/cb77229ff624d411cc32b0316650a6020bf9ba59). Checks, mobile và [staging #924](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52786362143/job/163389061417) thành công. Bản sửa giữ hai nguồn có căn cứ và ẩn mã thẻ khi hiển thị.
- [x] **G0 · [#925](https://github.com/thomasMinh1995/firstframe-ai/pull/925)** — Tích hợp tại `91f6fecb`. Checks, mobile và [staging #925](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52890651735/job/163742321620) thành công.
- [x] **QA · Ca 02 chẩn đoán** — Trên `91f6fecb`, 10/10 lượt khớp trace, một lỗi 503 đã phục hồi. Góp ý chưa hoàn tất. Giữ ca này ngoài lô sáu phim.
- [x] **Critic ba nguồn · Ngoại tuyến** — [a19d19e8](https://github.com/thomasMinh1995/firstframe-ai/blob/a19d19e8e788425d5c69e070abddc2ffd7069cb6/docs/plans/verify-story-to-pdf-p0/pr-10-body.md#L16-L23) đạt 77/77 kiểm thử và 6/6 lượt phát lại. Ba bản lưu khớp lần lượt 2, 2 và 3 nguồn, không lộ mã nội bộ.
- [x] **G0 · Tích hợp ba nguồn** — [#927](https://github.com/thomasMinh1995/firstframe-ai/pull/927) đã vào [dev 877663b7](https://github.com/thomasMinh1995/firstframe-ai/commit/877663b7fee2ecc3439fffa426c013751f276ec7). Trên bản [a19d19e8](https://github.com/thomasMinh1995/firstframe-ai/blob/a19d19e8e788425d5c69e070abddc2ffd7069cb6/docs/plans/verify-story-to-pdf-p0/pr-10-body.md#L16-L23), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52896697354) và [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52896697333) đều đạt. Lượt [staging #927](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52897908428) thành công trên `877663b7`.
- [x] **G0 · Thiếu nguồn phụ** — [#929](https://github.com/thomasMinh1995/firstframe-ai/pull/929) đã vào [dev 07c3cb24](https://github.com/thomasMinh1995/firstframe-ai/commit/07c3cb24af6c42dcaadbf79a900f9a82fc5192cc). [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52902846616) và [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52902846624) đều đạt trên bản PR `40af39b4`. Lượt [staging #929](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52903845910) thành công trên `07c3cb24`.
- [x] **G0 · Tích hợp [#931](https://github.com/thomasMinh1995/firstframe-ai/pull/931)** — [dev 846e7872](https://github.com/thomasMinh1995/firstframe-ai/commit/846e78720889fe8e319b5fd80834cf88ae1237c7) khớp `01d9188b`. [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314379) và [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314374) đạt. Lượt [staging #931](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918314361) trên `846e7872` đã thành công, gồm kiểm tra Compose, triển khai và kiểm tra HTTPS. Theo [báo cáo #931](https://github.com/thomasMinh1995/firstframe-ai/blob/846e78720889fe8e319b5fd80834cf88ae1237c7/docs/plans/verify-story-to-pdf-p0/pr-12-body.md#L11-L23), 40/40 kiểm thử chuyên biệt đạt. Phát lại ca 04–06 chưa đủ để kết luận toàn trình.
- [x] **G0 · Tích hợp #933** — [#933](https://github.com/thomasMinh1995/firstframe-ai/pull/933) đã vào [dev d108643b](https://github.com/thomasMinh1995/firstframe-ai/commit/d108643bc7684f35ce8d56cd3f0c4d18b8ffc8e2) (1/5). FirstFrame chỉ ghi thời điểm sớm nhất có thể thử lại khi Gemini Developer API trả 503 rõ ràng. Bước này chưa tự gửi lại. Trên `d108643b`, [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386759), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386671) và [Compose](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386679/job/163848606307) đã đạt. Lượt [staging #933](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52923386679) đã thành công.
- [x] **G0 · Tích hợp 5/5** — Chuỗi [phục hồi 503](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/plans/ai-reliability-recovery/plan.md#L58-L77) đã tích hợp đủ 5/5 bước qua [#933](https://github.com/thomasMinh1995/firstframe-ai/pull/933), [#935](https://github.com/thomasMinh1995/firstframe-ai/pull/935), [#936](https://github.com/thomasMinh1995/firstframe-ai/pull/936), [#937](https://github.com/thomasMinh1995/firstframe-ai/pull/937), [#938](https://github.com/thomasMinh1995/firstframe-ai/pull/938). Lượt [staging #938](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52932861506) đã thành công. Cờ `FIRSTFRAME_DRAFT_AUTO_RETRY` mặc định tắt.
- [ ] **G0 · Kiểm dịch vụ thật** — Đã đạt 8 ca PDF và 7 ca Chrome trong [kiểm thử cách ly](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/testing/draft-503-recovery.md#L19-L40) với provider giả. Chưa có bằng chứng nghiệm thu Gemini thật. Giữ lô thử phục hồi riêng với sáu dự án G0 của #353, không cộng điểm hoặc dùng chung dự phòng 96 lượt.
- [ ] **Critic · #356** — Kiểm góp ý mới sau khi đối chiếu phiên bản thực chạy. Với #927, đích sửa đứng đầu, hai đoạn đối chiếu đúng thứ tự đọc. Chặn nguồn mơ hồ, không sửa nhầm đoạn. Giữ hồi quy hai nguồn của #925. Với #929, thử riêng hành động lặp thiếu liên kết phụ. Chỉ hiện liên kết thứ hai khi xác minh đủ căn cứ. Giữ nguyên đích sửa. Với #931, thử mã thẻ đúng định dạng nhưng trỏ sai nội dung. Chỉ cho xem nguồn đã xác minh, giữ nguyên bản ghi và đích sửa.
- [ ] **Liên tục · #725 và #353** — Xác định lần đầu thiếu `2/action-2` tại Story Plan, theo dõi qua hai bản dàn cảnh, Writer và PDF. Chấm v1.1 riêng.
- [ ] **Dịch vụ · #353** — Kiểm tiếp tục từ điểm lưu, không ghi trùng. Xác minh lại SHA, cấu hình, tình trạng dịch vụ, trace và hạn mức trước lô mới. Không ghép các ca riêng. Tách lô [thử phục hồi 503](https://github.com/thomasMinh1995/firstframe-ai/blob/d108643bc7684f35ce8d56cd3f0c4d18b8ffc8e2/docs/plans/ai-reliability-recovery/plan.md#L58-L63) khỏi sáu ca #353. Nếu được duyệt thử tự nối, tắt thử lại ở trình chạy và đối soát từng lần gửi. Không ghép điểm hoặc dùng chung dự phòng 96 lượt.
- [x] **Frontend · G1/P23** — 6/6 mẫu ngắn đạt trên máy, gồm VI-2 và EN-2. Giữ hồi quy E trang 25, 80, 85–86, đổi vai và hoàn tác.
- [x] **Frontend · G1/P26** — [P26 #920](https://github.com/thomasMinh1995/firstframe-ai/pull/920) đã tích hợp. Kết quả đọc bản tạm và duyệt nhóm giữ các ngoại lệ và chặn lưu bản chưa hợp lệ.
- [x] **Frontend · G1/P25** — [P25 #921](https://github.com/thomasMinh1995/firstframe-ai/pull/921) đã tích hợp. MIX-2 và mẫu D yêu cầu đối chiếu từng dòng hai cột với trang gốc. Sửa chữ hoặc vai phải kiểm lại trước khi lưu.
- [x] **G1/P27 · Tích hợp** — [P27 #923](https://github.com/thomasMinh1995/firstframe-ai/pull/923), Checks, mobile và [staging #923](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52783396059/job/163378836126) đã hoàn tất. [Báo cáo P27](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md) tách mẫu tổng hợp, hồi quy A–E và nghiệm thu độc lập.
- [ ] **P29 · P0** — [#926](https://github.com/thomasMinh1995/firstframe-ai/pull/926) ghi nhận 10 biến thể và 12 ca duyệt nhóm tại máy. Sau khi tích hợp, 4/4 mẫu VI/EN dọc và ngang đạt trên Chrome tại máy, không ghi dữ liệu. Kiểm lại bốn mẫu trong phiên đăng nhập staging đúng SHA, dừng trước khi tạo dự án. Yêu cầu 4/4 mẫu đúng từng dòng, không thể xác nhận nếu dòng 5–6 sai vai hoặc chưa được xử lý.
- [x] **G1/P30 · Tích hợp** — [#928](https://github.com/thomasMinh1995/firstframe-ai/pull/928) đã vào [dev f67ebf25](https://github.com/thomasMinh1995/firstframe-ai/commit/f67ebf25283139fc1cee6516381ed00dab1c7164). [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52899498848) và [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52899498849) đều đạt trên bản PR [14dbccfe](https://github.com/thomasMinh1995/firstframe-ai/commit/14dbccfe747c88cc51946e61f09ae9fce63b0239). Lượt [staging #928](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52901226641) thành công trên `f67ebf25`.
- [ ] **P30 · P1** — `fix/pdf-rotated-page-preview` tại `65807a62` chặn đúng 12/12 mẫu lỗi và cho qua 15/15 mẫu an toàn trong từng tổ hợp giao diện tại máy. Lượt kiểm mobile riêng đạt 61/62, ca `chon-luot-tao-nhap` ở 320 px hết thời gian chờ API sau 10 giây. Chạy lại toàn bộ tại máy đạt 62/62, gồm ca trên. Chưa xác định nguyên nhân lần chờ quá hạn. Sau khi nhận #927, P30 tại `4067bf64` qua 24 mẫu PDF tại máy. Kiểm lại 9/9 mẫu chữ xoay và 6/6 đối chứng chữ thẳng trên staging.
- [x] **G1/P31 · Tích hợp** — [#930](https://github.com/thomasMinh1995/firstframe-ai/pull/930) đã vào [dev 9af545cf](https://github.com/thomasMinh1995/firstframe-ai/commit/9af545cf3f6c0ceed5268a978b057b1083545f5b). Bản PR [1398b6b7](https://github.com/thomasMinh1995/firstframe-ai/commit/1398b6b739a00801cd5eae3221bb12a694abca70) khớp bản tích hợp. Trên dev, [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52906525589) và [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52906525612) đều đạt. Lượt [staging #930](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52906525695) thành công trên `9af545cf`.
- [x] **P31 · Hồi quy tại máy** — Theo [bảng theo phim](https://github.com/thomasMinh1995/firstframe-ai/blob/9af545cf3f6c0ceed5268a978b057b1083545f5b/docs/plans/import-screenplay-pdf/plan.md#L279-L294), A–E giảm 349 → 297 lượt thoại có cờ. Đối chiếu 52/52 lượt bỏ cờ với trang gốc, giữ đủ 30 vị trí chặn. Số dòng cần xem trước thao tác giảm 3.232 → 3.128. Sau tám lựa chọn nhóm còn 1.493 dòng, trước đó là 1.597. Chưa phim nào đạt mục tiêu giảm 80% so với P19.
- [x] **G1/P32 · Tích hợp** — P32 ([#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932)) đã vào [dev cdb03310](https://github.com/thomasMinh1995/firstframe-ai/commit/cdb033107b21cbccf2e0ec253fc9964b39dc8d5d). Bản PR `ef4774b7` đạt [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918925827) và [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52918925857). Diff 368 dòng thêm và 31 dòng xóa. Trên `cdb03310`, [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067311), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067343) và [staging #932](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067273) đều đạt, gồm [Compose](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067273/job/163837766931), [triển khai và kiểm HTTPS](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52920067273/job/163838475903).
- [x] **G1 · Tích hợp P33–P34** — P34 · [#939](https://github.com/thomasMinh1995/firstframe-ai/pull/939) đã vào [dev a28ed08c](https://github.com/thomasMinh1995/firstframe-ai/commit/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241). Checks, Mobile và [staging #939](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52936619664) đều đạt. Còn kiểm trực tiếp trên bản nghiệm thu.
- [ ] **G1 · Hồi quy P33–P34** — P33 · [#934](https://github.com/thomasMinh1995/firstframe-ai/pull/934) đã vào `bdcc1421`. [P33 · hai mẫu trên staging](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/plans/import-screenplay-pdf/p32-p34.md#L109-L113) tại `430fb4b7` chỉ đến bản xem cuối. Kiểm Unicode giữ chữ và 0 cờ, VNI còn 3 cờ trước khi chọn và 0 sau chọn. Thử đổi cách đọc, hoàn tác và xác nhận lại. Dùng mẫu VI, EN và trộn. Kiểm chỉ dẫn nhiều dòng, tên ghép, nhãn OMITTED, cặp MORE/CONT’D, tên lặp và đầu trang. Trả dòng về duyệt, sửa tên hoặc lời để kiểm lại cả cặp dấu nối, hoàn tác và kiểm ca thiếu dấu hoặc đổi khổ. Giữ cảnh báo và chặn khi thiếu căn cứ. Sau xác nhận, mỗi mẫu P34 ba trang giữ 25 dòng nguồn, 9 quyết định chỉ lưu nguồn và 3 cảnh. Mẫu P32 riêng giữ 12 quyết định. Mở lại và xuất đúng cả hai bản, thử lại sau mất phản hồi chỉ tạo một dự án.
- [ ] **G1/P32 · Bắt buộc** — Theo [kiểm P32 trên staging](https://github.com/thomasMinh1995/firstframe-ai/blob/a94b698f758dfa412cf3bb02e71d2a3e82254f5a/docs/plans/import-screenplay-pdf/p32-p34.md#L76), trên `cdb03310`, mẫu ba trang có 12 dòng chỉ lưu nguồn. Trả nhóm, trả một mã và sửa mã lần lượt cho 6, 1 và 3 dòng cần kiểm. Đã hoàn tác và hủy trước tạo mới. Xác minh hai image trên cùng SHA có #939. Với mẫu tổng hợp VI/EN ba trang, kiểm 12 dòng dàn trang đã xác minh trong **Chỉ lưu nguồn**, trả từng dòng và cả nhóm về duyệt, hoàn tác, sửa mã và tiêu đề. Giữ cảnh báo khi còn nghi vấn. Dừng trước tạo mới. Kiểm lưu và xuất trong lượt toàn trình được phép.
- [ ] **P29–P31 · Staging** — Trên #928, tiện ích Chrome chặn chọn tệp sau khi đăng nhập. Kiểm lại 4 mẫu đổi khổ, 9 bản xoay, 6 đối chứng và hai cặp ngắt trang trên cùng bản nghiệm thu có #939. Dừng trước khi tạo dự án. So trước và sau trên cùng PDF khi chưa thao tác. Báo riêng VI và EN, không đặt số lượt tối thiểu phải giảm cho từng ngôn ngữ. Giữ cờ bắt buộc và đối chiếu 100% vị trí bỏ cờ với đáp án.
- [ ] **QA · G1/P27** — Giữ riêng ít nhất một phim dài tiếng Việt và một phim dài tiếng Anh có quyền thử. Hai người gắn nhãn độc lập trước khi xem dự đoán. Tách bộ A–E dùng sửa lỗi, bộ tổng hợp và bộ nghiệm thu. Báo riêng ca trộn.
- [ ] **Backend và frontend · G1/P27** — Kiểm lại nhập → duyệt → lưu → sửa → mở lại → xuất v1/v2 sau triển khai. Thử HTTP 413 qua proxy với phiên đã đăng nhập. Đo trên máy 8 GiB và điện thoại thật, giữ hồi quy giới hạn, xung đột, tắt cờ và khôi phục.
- [ ] **G8b · U5** — U5a kiểm 3 → 1 → 2 → quay lại với nháp ngoài nguồn. U5b đổi nguồn khi chưa lưu, chặn cả ba đích cũ và giữ nháp. So số lượt và thời điểm tự lưu khi bật và tắt Mực. Thu hồi từng nguồn, kể cả khi phản hồi cũ đến muộn. Thử cả khi tắt Mực.
- [ ] **Sản phẩm và QA · G2–G8** — Khóa trước R1–R4, ghi người chịu trách nhiệm và phiên bản dữ liệu. Chỉ mở từng phần ghi, học hoặc nhắc chủ động khi qua các ca tương ứng.
- [ ] **Backend và frontend · G2/G5** — Tách lưu việc cá nhân khỏi kịch bản. Thử K1a–K1b khi G3 tắt. Với cảnh báo và duyệt nhiều cảnh, kiểm K4e–K4h, gồm quay lại dự án, đổi nguồn, mất phản hồi và duyệt từ tab cũ sau khi chọn **Có chủ ý**.
- [ ] **Frontend · G2** — Ngay khi G0 và A1–A9 đạt, làm so sánh hai bản trên Vải đầu mùa. Thử tìm chi tiết trực tiếp và gián tiếp trước khi đề nghị mở G3.

Ghi kết quả từng nhóm G1 vào ma trận G1 và kiểm an toàn P32. P28 chỉ ghi quyết định trong báo cáo P27. Phép đo A/D thuộc G4a, có thể chạy trước G5, G4b và trước khi tích hợp Claude.

## 2. Rà các kế hoạch cũ và phần cần điều chỉnh

| Nguồn đã rà | Hiện trạng và cách xử lý |
|---|---|
| [Roadmap](../../roadmap.md), [MVP tiếng Việt](../vietnam-first-screenplay-mvp.md), [thiết kế](../../../DESIGN.md) | Giữ sáu bước, viết tay, nguồn có phiên bản và PDF. Công cụ nâng cao mở theo nhu cầu. Các cam kết thử với người dùng, #7, #22 và #26 vẫn được đánh giá riêng. Phạm vi mới kết thúc ở trang kịch bản. |
| [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353), [kế hoạch P0](../verify-story-to-pdf-p0/plan.md), [sáu giai đoạn phim gia đình](../family-film-duration-and-story/plan.md) | Dùng bảng 12 bước sau lượt 26 của #353 cho thứ tự hiện hành. Giữ phụ thuộc thời lượng, dữ liệu kín và kiểm cuối từ lộ trình cũ. Rà bằng chứng từng bước 01–10 trước khi sửa lại hoặc đóng việc. |
| [Nguồn và trình tự](../story-plan-and-scene-fidelity/plan.md), [thoại](../align-dialogue-with-scene-actions/plan.md), [trước khi in](../review-screenplay-before-pdf/plan.md) | Tái dùng kiểm tra sai người, sai thứ tự, cắt cảnh, lời khóa, trùng và bản in. Góp ý nghệ thuật toàn phim ở G5 là chức năng bổ sung. Không biến sở thích biên tập thành lỗi chặn xuất. |
| [Khôi phục Writer](../writer-repair-resume/plan.md), [giới hạn AI](../ai-usage-limits/plan.md), [tiến độ](../streaming-interfaces.md) | Giữ giới hạn và checkpoint. Phân biệt dịch vụ từ chối, kết quả gửi chưa rõ và nội dung không đạt. Không thêm vòng thử lại chung cho mọi lỗi 503. |
| [#874](https://github.com/thomasMinh1995/firstframe-ai/issues/874), [A1–A9](../import-screenplay/acceptance.md) | Issue đã đóng. Có bằng chứng kỹ thuật cục bộ cho TXT/Fountain. Chưa suy ra pilot hay staging đạt. Không làm lại 13 PR nhập văn bản. |
| [#894](https://github.com/thomasMinh1995/firstframe-ai/issues/894), [kế hoạch nhập PDF](../import-screenplay-pdf/plan.md) và [lộ trình song ngữ](../import-screenplay-pdf/p19-p28.md) | P01–P18 xây luồng nhập v2. P19 đo nền. P20–P21 xử lý mã lề và tiêu đề. P22 đã xử lý ranh giới cảnh. P24 đã tách lề trang, P23 đã xử lý người nói. P26 đã có bản xem tạm và duyệt theo nhóm. P25 đã tách chỉ dẫn và chặn lưu khi chưa xác nhận thứ tự hai cột. P27 đã tích hợp, còn kiểm độc lập và kiểm lại trên staging. P29–P34 đã tích hợp. Còn nghiệm thu trực tiếp, gồm an toàn P32, hồi quy P33–P34, toàn trình và PDF1–PDF6 trước khi mở thử. |
| Story Memory và phân tích ảnh hưởng | Giữ bốn PR nền của G2. Lưu việc riêng ở G2. **Có chủ ý** chỉ xử lý đúng cảnh báo biên tập. Khóa theo phạm vi ở G3, ngữ cảnh chung ở G4a. G4b bổ sung liên hệ ngữ nghĩa khi đạt K3. |
| [Ngữ cảnh Writer](../writer-scene-context/plan.md), [nguồn khi sửa](../screenplay-assistance-source-context/plan.md), [xem trước](../screenplay-revision-preview/plan.md) | Giữ cảnh đích, mốc vào và lựa chọn đã duyệt. G4a bổ sung liên kết xa có căn cứ. G5 dùng lại xác nhận từng phạm vi. |
| [#354](../route-models-by-workflow-stage/plan.md), [báo cáo #355](../benchmark-gemini-by-stage/ket-qua.md), [runtime](../../../backend/app/runtime.py) | Báo cáo lịch sử chưa xác nhận năm bước. Dev đã có định tuyến qua #841, chuẩn bị dữ liệu #843 và công cụ niêm phong #845. Xác minh lại trace và biên nhận. Các issue #354, #355, #366, #367 và #409 vẫn mở tại lúc rà. Chưa có đối chứng chọn model thắng. |
| Tour Vải đầu mùa và Mực | Tour nền đang có thay đổi local. Giữ luồng mẫu độc lập, không gọi AI. Kiểm lại trên cùng SHA trước G8a. |
| Hồ sơ và cá nhân hóa | G7 dùng mẫu do tác giả đồng ý lưu. Không biến suy luận thành khóa hay chuyển dữ liệu sang dự án khác. |

Các liên kết tương đối trỏ tới bộ tài liệu trong workspace, gồm cả plan đang ở local. Khi chuyển giao, đối chiếu SHA của mã và bằng chứng đã lọc trước khi đóng việc.

<a id="g0"></a>

## 3. G0 · Chứng minh luồng ngắn trước khi đổi hành vi AI

**Chịu trách nhiệm** — QA khóa hồ sơ, backend điều tra bước sai đầu tiên, biên tập viên chấm lời thoại và nhịp kết. Người phụ trách sản phẩm quyết định thử giới hạn.

1. **G0 chưa đạt.** Lô cũ dừng do 503. #917, #919 và [#922](https://github.com/thomasMinh1995/firstframe-ai/pull/922) đã tích hợp. Theo [biên bản ngoại tuyến](https://github.com/thomasMinh1995/firstframe-ai/blob/0029bc3e532f3104497fc58daa9cb39666d2f747/docs/plans/verify-story-to-pdf-p0/pr-7-body.md) của #922, 274/274 ca đạt nhưng nhóm phát lại mở rộng còn lệch nhãn `gate-question`. Sự cố dung lượng sau #917 và #918 đã được xử lý. Hai lượt thăm dò đều HTTP 200, chỉ một lượt đạt dẫn chứng. Monitoring ghi nhận thêm 503 ngoài hai lượt này. Tạm hoãn lô mới. Giữ riêng kết quả chất lượng, lỗi dịch vụ và tình trạng triển khai.
   - **Sau #922** — Ca 02 có hai lỗi 503, Critic gặp `invalid_card`. Giữ kết quả này làm mốc trước sửa.
   - **Sau #924** — Theo [kết quả ngoại tuyến](https://github.com/thomasMinh1995/firstframe-ai/blob/cb77229ff624d411cc32b0316650a6020bf9ba59/docs/plans/verify-story-to-pdf-p0/pr-8-body.md#L31-L34), bộ kiểm Critic đạt 486/486. Trên staging, ca 02 trên #924 không gặp 503 nhưng góp ý vẫn bị chặn ở bước kiểm trích dẫn. v1 trượt từ Story Plan qua PDF, v1.1 đạt khi chấm lại. Giữ v1 làm điều kiện G0. Tách lỗi trích dẫn khỏi lỗi liên tục.
   - **Sau #925** — Theo [báo cáo #925](https://github.com/thomasMinh1995/firstframe-ai/blob/91f6fecbdd9f89b7efc85bee040fd7c62892edde/docs/plans/verify-story-to-pdf-p0/pr-9-body.md#L16-L22), 52/52 kiểm thử đạt. Khi phát lại ca 02 của #924, phản hồi gốc và bản chuẩn hóa đều cho đúng hai đích, đúng thứ tự và nguyên văn. Không gọi model khi phát lại.
   - **Staging riêng ngày 31/12** — Trên `91f6fecb`, Critic bị chặn tại lượt 3 trước lỗi 503 ở lượt 7. Phản hồi mới báo `invalid_card` trên cả hai phiên bản khi phát lại. v1 đạt 8/9 mốc, v1.1 đạt 11/11. Lô nghiệm thu mới chưa chạy.
   - **Critic ba nguồn** — [#927](https://github.com/thomasMinh1995/firstframe-ai/pull/927) đối chiếu lại chính phản hồi bị chặn trên #925. Giữ nguyên kết quả của lần chạy cũ. Kết quả phát lại không thay thế kiểm chứng đầu ra mới hoặc điểm liên tục v1.
   - **Critic thiếu nguồn phụ** — Ca 02 trên `877663b7` nêu hai vị trí nhưng chỉ khai báo nguồn chính, dẫn tới `invalid_card`. Theo [báo cáo 40af39b4](https://github.com/thomasMinh1995/firstframe-ai/blob/40af39b43305def217bc15e3320797883797ba39/docs/plans/verify-story-to-pdf-p0/pr-11-body.md#L16-L31), [#929](https://github.com/thomasMinh1995/firstframe-ai/pull/929) đạt 114/114 kiểm thử và 8/8 lượt phát lại ngoại tuyến. G0 chờ góp ý mới và sáu ca v1.
   - **Sau #931** — Ca 04 còn thiếu bằng chứng về trạng thái vật trước khi buông. Ca 05 vẫn chặn lời đồng ý sai thời điểm. Ca 06 thiếu phản hồi `outline_cut_review` ở lần đầu và còn lỗi ký tự ở bản thứ hai. Kiểm lại bằng đầu ra mới trên cùng phiên bản. Giữ các lượt phát lại ngoài lô sáu ca v1.
2. **Phạm vi từng issue.** [#725](https://github.com/thomasMinh1995/firstframe-ai/issues/725) kiểm vật được gọi theo cách khác, thao tác thực tế và điểm dừng. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) kiểm nguồn, nghĩa, nhãn và lời góp ý hiển thị. #353 kiểm cả hành trình. Phát lại đúng phiên bản trước, dùng phản ví dụ cho từng lỗi, không sửa theo tên phim.
3. **Điều kiện đạt ngoại tuyến.** Đối chiếu 58 mốc có nguồn qua bước 01–03. Bước 04–06 giữ 12/12 biến thể đúng và loại 32/32 sai của #704. Bước 07–08 chỉ giữ cảnh đã xác minh, kiểm lại điểm nối sau tối đa một lượt tự sửa dàn cảnh. Bước 09–10 giữ người nói, lời cuối và thứ tự. Ghi lỗi lọt, chặn nhầm và chưa rõ riêng. Đối chiếu BK-07 cả nhóm chính và mở rộng, không ép trả lời câu còn mở hoặc hiển thị mã nội bộ.
4. **Phục hồi.** Khi được phép bật thử, chỉ tab tạo bản nháp còn hiển thị được tự nối một lần sau 503 xác định. Tắt retry của trình chạy. Máy chủ kiểm quyền, phiên bản và hạn mức ngay khi nhận lệnh. Hai tab chỉ được khởi động một lượt xử lý. Mất phản hồi thì đọc lại trạng thái, không gửi lại POST. Dừng nếu gặp 429, không rõ kết quả, có nguy cơ gửi trùng, ghi đè, thiếu trace hoặc vượt ngân sách. Khi dừng, tắt cờ và nạp lại backend. Kiểm GET không còn `auto_continue_at`, từ chối POST tự động cũ, không có lần gửi mới sau 95 giây. Xác minh tiếp tục tay và xuất bản đã lưu. Thử ngắt kết nối, 429, 503 khi viết thường, khi sửa lần cuối và mất phản hồi sau ghi. GET/POST thống nhất quyền tiếp tục. Khi dùng hết lượt sửa, từ chối nối theo #891, giữ cảnh đã lưu. Không gửi lại yêu cầu chưa rõ kết quả.
5. **Đạt staging khi được giao.** Đối chiếu SHA triển khai với frontend, backend và hai image. Khóa lại bộ QA theo SHA đó, kiểm cấu hình, nguồn, tình trạng dịch vụ, hạn mức và Langfuse. Không nối checkpoint khác phiên bản chính sách. Sáu dự án mới, sáu brief gốc 4+2, không góp ý tay, một cấu hình Flash-Lite, billing tắt. Dự phòng 96 lượt gồm lỗi, tối đa 16/ca, 180 giây/yêu cầu. Dừng khi lỗi lặp (kể cả HTTP 503 hoặc 429 cùng mã lần hai trong lô), đổi SHA, thiếu trace, hết quota hoặc có nguy cơ gọi trùng. Giữ từng kết quả, không chạy bù.
6. **Ra G0.** Đạt 6/6 theo [v1](../../evaluations/screenplay-quality-rubric-v1/README.md), 58/58 mốc, 13/13 điểm dừng, A/B 5/5 tại dàn cảnh áp dụng, Writer và PDF. Sáu PDF khớp bản chọn, 0 thoại lặp, 120–180 giây/phim, 100% lượt gửi khớp trace. Chấm [v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) riêng. Ghi thời lượng ước tính và đọc diễn riêng, đánh giá mở–diễn tiến–kết, quan hệ và khoảng lặng. Kiểm lại #725, #356 trên đầu ra mới. Một tiêu chí còn thiếu giữ kết luận tương ứng mở.

## 4. G1 · Nhập PDF tiếng Việt, tiếng Anh và kịch bản trộn

G1 chỉ đạt kỹ thuật khi đủ PDF1–PDF6 và qua hai lượt trên cùng SHA staging có #932, #934 và #939. Trong phiên đăng nhập, kiểm lại P29–P31, an toàn P32 và hồi quy P33–P34 rồi dừng trước khi tạo dự án. Khi được phép, kiểm toàn trình từ chọn tệp đến xác nhận, lưu, mở lại và xuất v1/v2.

Dùng [kế hoạch P19–P28](../import-screenplay-pdf/p19-p28.md) để chia việc và ma trận PDF1–PDF6 để quyết định nghiệm thu. Cùng một tệp phải giữ nguyên chữ, thứ tự, vai, mã và người nói trong bốn tổ hợp giao diện Việt/Anh × ngôn ngữ sáng tác Việt/Anh. Không tự dịch, không gọi AI khi nhập, không gửi PDF gốc. Chỉ ghi sau khi tác giả xác nhận bản duyệt hợp lệ.

**Bằng chứng đến lần rà này**

- [P02](https://github.com/thomasMinh1995/firstframe-ai/pull/896) dùng PDF.js với worker cục bộ. [P03](https://github.com/thomasMinh1995/firstframe-ai/pull/897), [P04](https://github.com/thomasMinh1995/firstframe-ai/pull/898) và [P05](https://github.com/thomasMinh1995/firstframe-ai/pull/899) báo khớp chữ, thứ tự dòng, vai, ranh giới và người nói trên 24 PDF tổng hợp. Giữ các ca phim thật chưa đo cho đợt đánh giá độc lập.
- [P06](https://github.com/thomasMinh1995/firstframe-ai/pull/900) cho thấy hai tài liệu cùng số ký tự có thể tạo yêu cầu ở hai phía của trần 8 MiB. Đo JSON UTF-8 thực, giữ trần thấp hơn khi triển khai quy định chặt hơn. Với 21 bản cực đại, SQLite mô phỏng chiếm khoảng 96 MB. Đo 20 lượt tự lưu thật trước khi quyết định có cần tải lịch sử theo yêu cầu. Không xóa lịch sử để đạt chỉ tiêu.
- [P07](https://github.com/thomasMinh1995/firstframe-ai/pull/901) cho backend đọc bản dài có nguồn PDF v2 do server xác lập. [P08](https://github.com/thomasMinh1995/firstframe-ai/pull/902) đã báo thử GET mô phỏng 101 cảnh trên 320, 390 và 1440 px. Phép thử này chưa chứng minh lưu được phim. Các đề xuất AI ở G4–G5 cho dự án PDF chỉ được thử sau khi xác minh riêng phạm vi dữ liệu gửi, quyền truy cập và giới hạn ở cả UI lẫn API.
- [P09](https://github.com/thomasMinh1995/firstframe-ai/pull/903) ghi nhận mẫu SQLite 101 cảnh giữ được v1 sau 20 lần tự lưu. Phản hồi 763.754 byte. [P10](https://github.com/thomasMinh1995/firstframe-ai/pull/904), [P11](https://github.com/thomasMinh1995/firstframe-ai/pull/905) và [P12](https://github.com/thomasMinh1995/firstframe-ai/pull/906) bổ sung hợp đồng v2, dựng lại bản duyệt và ghi sau xác nhận. [P13](https://github.com/thomasMinh1995/firstframe-ai/pull/907) hỗ trợ chọn và đối chiếu PDF. Các kết quả thành phần này chưa thay được P16–P18.
- [P14](https://github.com/thomasMinh1995/firstframe-ai/pull/908) đã bổ sung duyệt dòng và khối, sửa vai, người nói và hoàn tác. [P15](https://github.com/thomasMinh1995/firstframe-ai/pull/909) đã tích hợp điều hướng theo cảnh và trang.
- [P16 #910](https://github.com/thomasMinh1995/firstframe-ai/pull/910) nối xác nhận, mở v1 và tra cứu sau mất phản hồi. [P17 #911](https://github.com/thomasMinh1995/firstframe-ai/pull/911) kiểm kỹ thuật local, sửa liên kết người nói và giảm duyệt dòng trắng. [P18 #912](https://github.com/thomasMinh1995/firstframe-ai/pull/912) bổ sung cấu hình tắt mặc định và kiểm quay lại khi cờ lệch.
- [P19 #913](https://github.com/thomasMinh1995/firstframe-ai/pull/913) thêm sáu ca VI/EN/trộn bên cạnh 24 PDF tổng hợp. Kiểm nghiêm ngặt còn trượt 5/6 ca. Năm PDF tiếng Việt A–E dùng để tìm lỗi có 412/708 mốc đầu cảnh tham khảo khớp vị trí và 4.075 dòng cần duyệt. Mẫu D có 414 dòng.
- [P20–P21 #914](https://github.com/thomasMinh1995/firstframe-ai/pull/914) tách mã lề, nhận diện tiêu đề VI/EN. Trên cùng 554 trang, khớp 707/708 mốc, khôi phục 281/281 mốc dính số. Dòng cần duyệt tăng lên 4.401. Hai mẫu MIX đạt, VI-1, VI-2, EN-1 và EN-2 vẫn trượt khi kiểm nghiêm ngặt. [Đo lại trên máy](https://github.com/thomasMinh1995/firstframe-ai/blob/4abdf1d2631b772646149a755520cb1238920a6b/docs/plans/import-screenplay-pdf/p19-p28.md#L153-L169) chưa xác nhận lưu năm phim thật. Mốc theo quy tắc và số dòng cần xem không thay thế điểm chất lượng độc lập P27.
- [P22 #915](https://github.com/thomasMinh1995/firstframe-ai/pull/915) khớp 708/708 mốc tham khảo trên A–E. Dòng cần xem giảm từ 4.401 xuống 3.918. Bốn mẫu VI/EN vẫn trượt kiểm nghiêm ngặt do lỗi đầu trang, chân trang và người nói. Chưa xác minh ranh giới ngoài tập tham khảo hoặc nghiệm thu G1.
- [P24 #916](https://github.com/thomasMinh1995/firstframe-ai/pull/916) giữ 708/708 mốc. Kiểm nghiêm ngặt tăng từ 2/6 lên 4/6 mẫu. Ở mốc này còn VI-2 và EN-2. Số dòng cần xem tăng từ 3.918 lên 3.986, cần theo dõi ở P26. Bốn lần lưu và mở lại trên SQLite tạm chỉ bao phủ VI-1 và EN-1 ở hai ngôn ngữ giao diện. Chưa nghiệm thu G1.
- [P23 #918](https://github.com/thomasMinh1995/firstframe-ai/pull/918) khớp 6/6 mẫu song ngữ và 708/708 mốc tham khảo. Dòng cần xem giảm từ 3.986 xuống 3.244. Năm phim A–E mới kiểm đến màn duyệt trên máy. P27 vẫn cần nhãn độc lập và staging.
- [P26 #920](https://github.com/thomasMinh1995/firstframe-ai/pull/920) đã vào [dev 45c5ccb7](https://github.com/thomasMinh1995/firstframe-ai/commit/45c5ccb756657ace9fed3e5dc7e6225799705bfa). Trước thao tác còn 3.244 dòng cần xem, giảm 20,4% so với 4.075 dòng ở P19. Sau tám lựa chọn nhóm còn 1.609 dòng. Không mẫu nào đạt mục tiêu giảm 80% trước thao tác. Giữ 10 vị trí chặn của riêng P26.
- [P25 #921](https://github.com/thomasMinh1995/firstframe-ai/pull/921) đã vào [dev 015042d1](https://github.com/thomasMinh1995/firstframe-ai/commit/015042d19868def8d90eb55c2c4dcacc1facb985). Cùng bộ A–E còn 3.232 dòng trước thao tác và 1.597 sau tám lựa chọn nhóm. Có 30 vị trí chặn lưu, gồm 10 vị trí cũ và 20 dòng hai cột ở D đã có cảnh báo. Tác giả xác nhận thứ tự đọc. Mục tiêu giảm 80% từng phim chưa đạt và không chặn P27.

- [P27 #923](https://github.com/thomasMinh1995/firstframe-ai/pull/923) đã vào [dev 9feca6dc](https://github.com/thomasMinh1995/firstframe-ai/commit/9feca6dc06e563d7e65327a0abdc911cc18b3c1a). [Hồi quy A–E](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md#L30-L42) khớp P25, giữ 30 vị trí chặn. Một số mẫu ngắn có trên 10% lượt cần xem. Đây là số liệu hồi quy. PDF3 chưa đủ bằng chứng độc lập. Sáu PDF xuất trên staging khớp 8.260 dòng trước khi triển khai P27. [Sau triển khai](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52783396059), đối chiếu lại ba dự án có sẵn và sáu PDF vẫn khớp. Lượt nhập mới dừng trước khi tạo dự án.
- **Kiểm bổ sung** — 22 PDF trên `9feca6dc` và 4 ca đổi khổ trên `cb77229f`. Phiếu chặn G1 ghi rõ hai lỗi, phạm vi và tiêu chí kiểm lại.

### Thứ tự công việc G1

| Mốc | Việc và điều kiện chuyển tiếp |
|---|---|
| P19 → P20 + P21 · Đã tích hợp | Giữ sáu mẫu, 24 mẫu cũ, mã nguồn gốc và bốn tổ hợp ngôn ngữ. Theo dõi riêng sai lệch đã biết và lỗi mới. |
| P22 · Đã tích hợp | Giữ hồi quy 296 mốc từng bị sót, gồm 292 mốc nhận thẳng và 4 mốc cần duyệt. Giữ 74 hàng có mã chưa khớp tiêu đề để tác giả kiểm tra. |
| P24 · Đã tích hợp | Giữ 126/126 chân trang A và 86/86 nhãn bản sửa E trong nguồn, ngoài nội dung cảnh. Kiểm tên cuối trang 85 và lượt thoại qua trang. |
| P23 · Đã tích hợp | Giữ người nói và chỉ dẫn khi qua trang, đổi vai hoặc hoàn tác. Kiểm cả tên sửa tay và ca thiếu tên. |
| P26 · Đã tích hợp | Theo dõi số dòng và số quyết định khi duyệt nhóm. Chấm PDF3 trước khi duyệt. |
| [P25 #921](https://github.com/thomasMinh1995/firstframe-ai/pull/921) · Đã tích hợp | Giữ hồi quy montage, cảnh im lặng và MIX-2. Chặn lưu nếu chưa giữ đủ nội dung hoặc chưa xác nhận thứ tự hai cột. |
| [P27 #923](https://github.com/thomasMinh1995/firstframe-ai/pull/923) · Đã tích hợp | Chưa đủ bằng chứng cho PDF1–PDF6. Xem điều kiện còn thiếu. Chưa đề xuất pilot 5 tác giả. |
| P28 · [Quyết định trong P27](https://github.com/thomasMinh1995/firstframe-ai/blob/9feca6dc06e563d7e65327a0abdc911cc18b3c1a/docs/plans/import-screenplay-pdf/p27.md#L77) | Giữ quy tắc hiện tại. Chưa đề xuất AI hay đổi API. |
| P29 · P0 | [#926](https://github.com/thomasMinh1995/firstframe-ai/pull/926) xử lý sai vai khi đổi khổ. Khi thiếu dấu nối và vai chưa rõ, duyệt nhóm số trang vẫn phải giữ bước kiểm lời thoại. Chặn mở thử đến khi kiểm lại. |
| P30 · P1 | Đã tích hợp [#928](https://github.com/thomasMinh1995/firstframe-ai/pull/928). Đã kiểm cảnh báo xoay và khóa phân tích tại máy trên VI/EN, 320, 390 và 1440 px. Đã triển khai lên staging. Còn kiểm trong phiên đăng nhập trước khi mở thử. |
| P31 · P1 | [#930](https://github.com/thomasMinh1995/firstframe-ai/pull/930) đã qua staging. Tại máy, lượt có cờ giảm 16 → 12 ở P01 và 3 → 1 ở P19. Đo riêng cảnh báo bảng mã và vắt trang. Chỉ giữ quy tắc giảm được lượt duyệt dư mà vẫn đúng và an toàn. |
| P32 · P0 · Bắt buộc | Kiểm quyền trả dòng về duyệt, hoàn tác, xác nhận lại khi sửa và bảo toàn nguồn qua hai lượt. Ghi kết quả riêng cho từng lượt. |
| PDF3 · Chưa đủ bằng chứng | ≤ 10% lượt thoại chuẩn cần xem trên từng phim dài độc lập, trước thao tác. Mỗi phim phải tự đạt. Mẫu ngắn, phim tổng hợp và A–E chỉ dùng hồi quy. G1 vẫn cần PDF1–PDF6 và staging. |

### P32–P34 · Giảm số dòng cần duyệt

Theo [kế hoạch nhập PDF](../import-screenplay-pdf/plan.md) và [mốc P32](https://github.com/thomasMinh1995/firstframe-ai/blob/cdb033107b21cbccf2e0ec253fc9964b39dc8d5d/docs/plans/import-screenplay-pdf/p32-p34.md), P32 ([#932](https://github.com/thomasMinh1995/firstframe-ai/pull/932)) đã vào [dev cdb03310](https://github.com/thomasMinh1995/firstframe-ai/commit/cdb033107b21cbccf2e0ec253fc9964b39dc8d5d). P33 đã tích hợp qua [#934](https://github.com/thomasMinh1995/firstframe-ai/pull/934) tại `bdcc1421`. Đối chứng P32 ở `cdb03310`. Bản đo `a94b698f` dựa trên `d108643b`. Đầu PR khi ghép là `dd3eb133`. Xem [kết quả P33 · a94b698f](https://github.com/thomasMinh1995/firstframe-ai/blob/a94b698f758dfa412cf3bb02e71d2a3e82254f5a/docs/plans/import-screenplay-pdf/p32-p34.md#L92-L107) và [phiếu đo P33](https://github.com/thomasMinh1995/firstframe-ai/blob/a94b698f758dfa412cf3bb02e71d2a3e82254f5a/docs/plans/import-screenplay-pdf/checklist.md#L66-L67). Kết quả tại máy giảm từ 1.493 xuống 790 dòng trước thao tác. Đã kiểm hai mẫu đến trước tạo mới tại `430fb4b7`. P34 · [#939](https://github.com/thomasMinh1995/firstframe-ai/pull/939) đã vào [dev a28ed08c](https://github.com/thomasMinh1995/firstframe-ai/commit/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241). Checks, Mobile và [staging #939](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52936619664) đều đạt. Còn kiểm trực tiếp trên bản nghiệm thu. Mục tiêu giảm ≥ 80% trên từng phim được theo dõi riêng.

| Bước | Phạm vi | Cách kiểm |
|---|---|---|
| P32 | Số trang và mã cảnh đã xác minh | Đối chiếu từng dòng với nguồn, cho trả lại để duyệt và hoàn tác. Tác giả vẫn xác nhận trước khi ghi. |
| P33 | Cảnh báo VNI dư trong vùng Unicode | So độ rộng cụm in với hai cách đọc. Giữ cờ nếu thiếu đối chứng, phông không đều hoặc còn cảnh báo khác. |
| P34 | Sai vai và các nhóm còn lại ở D, E | Sửa vai trước, kiểm lại tên, lời và thứ tự. Giữ đủ 30 vị trí chặn trên A–E. |

**Đã đo** · Trước thao tác, A–E giảm từ 4.075 dòng ở P19 xuống 3.128 ở P31 (23,2%). Chưa phim nào trong 5 phim đạt mức giảm ≥ 80% so với chính phim đó ở P19. Mốc 1.493 dòng của P31 chỉ có sau tám lựa chọn nhóm. Ở P32 (`ef4774b7`), 1.493 dòng là kết quả trước thao tác, giảm 63,4% so với P19. Đã đối chiếu 451 số trang và 1.184 mã cảnh. Giữ 138 ngoại lệ, 30 vị trí chặn và 297 lượt thoại có cờ. Vẫn chưa phim nào đạt 80%. Chưa đo thời gian duyệt của tác giả.

**Mục tiêu** · Đo từng phim trước thao tác sau mỗi bước. A–E lần lượt còn tối đa 190, 179, 189, 82 và 173 dòng. P32 đo được 301, 319, 340, 245 và 288 dòng, còn phải giảm tương ứng 111, 140, 151, 163 và 115 dòng. Dự báo ban đầu là 806 dòng. P33 tại máy còn 122, 122, 119, 245 và 182 dòng. Trong 703 dòng ra khỏi danh sách có 517 dòng trực tiếp, 170 dòng liên quan và 16 mã cảnh đủ điều kiện P32. Giữ 30 vị trí chặn, lượt thoại có cờ giảm 297 → 127. Sau P33, D và E còn phải giảm 163 và 9 dòng. Không dùng tổng để bù phim trượt hay dùng số dòng thay tỷ lệ lượt thoại chuẩn của PDF3.

**P34 đã đo** — Theo [kết quả P34](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/plans/import-screenplay-pdf/p32-p34.md#L145-L162), trước thao tác A–E còn 116, 103, 119, 77 và 96 dòng. Tổng 790 → 511, giảm 87,5% so với P19. Cả 5/5 phim đạt mục tiêu giảm ≥ 80%. Giữ 30 vị trí chặn, 708 mốc cảnh và 25.143 dòng nguồn. Đã đối chiếu 279/279 dòng hết cờ. Lượt có cờ giảm 127 → 97, số lượt đề xuất tăng 4.169 → 4.176. Chưa đo phút duyệt. D sát ngưỡng nhất với 77/82 dòng. Dự báo P34 ban đầu là 552 dòng, cập nhật còn 536 sau P33. Giữ PDF3 độc lập.

### Hồi quy nền P01–P18

| Phạm vi đã tích hợp | Luồng cần kiểm lại | Điều kiện nghiệm thu |
|---|---|---|
| P02–03 | Đọc local trong worker, kiểm font và tọa độ, hủy, đổi nguồn. Chuyển VNI theo vùng. | 24 tệp có kết quả theo trang hoặc lỗi đúng vị trí, không tải nguồn ra ngoài. Cặp Unicode/VNI cùng nội dung cho chữ đúng trên bảng chuẩn, không chuyển hai lần. Đo lại chi phí phụ thuộc sau P02. |
| P04–05 | Ghép dòng theo vị trí, tách số lề, nhận cảnh và thoại nối trang, giữ chỉ dẫn diễn xuất, V.O., O.S., tin nhắn, intercut và đoạn bỏ cảnh. | So văn bản phẳng, giữ bố cục và bản xử lý lề trên cùng tệp. Ca kiểm cục bộ trang 2 của bản 126 trang có 4 tiêu đề và 6 nhãn có lời ngay trên trang. Kiểm riêng lượt tiếp từ trang trước và nhãn có lời ở trang sau. Đo PDF1–PDF2 trong phụ lục. |
| P06–09 | Đo dung lượng JSON, proxy, SQLite, bộ nhớ, lịch sử và PDF trước khi chốt trần. Mở đọc tương thích trước ghi. | Kiểm 59/60/61 cảnh, 999/1.000/1.001 khối, sát và vượt trần mới. Mục tiêu thử 250 trang, 300 cảnh, 500 khối/cảnh, 10.000 khối/phim, 600.000 ký tự. Cả nhập và lần lưu sau đi qua giới hạn thực. Quá cỡ báo trước, không cắt. |
| P10–12 | Hợp đồng nhập v2, dựng lại trên server, lưu nguồn, dàn cảnh và bản viết v1 trong một giao dịch. | Mất phản hồi, hai tab, nhấp đôi chỉ tạo một dự án. Sai chủ, sửa payload, dùng lại khóa với dữ liệu khác bị từ chối. Tắt cờ vẫn tra được yêu cầu cũ. |
| P13–16 | Chọn PDF, đối chiếu trang ↔ đoạn, sửa vai, tách/gộp, hoàn tác, xác nhận rồi mở cảnh. | Không gửi nội dung trước xác nhận. Không gửi PDF nhị phân. Hủy giữ dự án cũ. Sửa cảnh đầu, giữa, 61 và cuối, mở lại, khôi phục, xuất riêng v1/v2. |
| P17–18 | Dùng lại bằng chứng local, hồi quy A1–A9, tắt cờ và phục hồi tại P27. | Cờ nhập và PDF tách riêng, mặc định tắt. Khi đã có dữ liệu v2, chỉ quay về bản đọc và lưu được v2. Dừng nhận mới vẫn tra cứu, sửa và xuất được phim đã nhập. |

Giữ A–E trong môi trường được phép. Không sao chép vào repo, CI, prompt, trace hay issue. Dùng mẫu tự soạn cho kiểm hồi quy. OCR tự động, DOCX và FDX để đợt riêng. Chỉ đề nghị thử giới hạn khi G1 đạt PDF1–PDF6 và cả hai lượt trên cùng SHA staging có #939, gồm kiểm an toàn P32 và hồi quy P33–P34. Không chờ P28 để nghiệm thu G1 hoặc mở G2 trên PDF khi các điều kiện khác đã đủ.

## 5. G2 · So phiên bản và quản lý việc cá nhân

Giữ bốn nhánh nền trong kế hoạch chi tiết. Phần đọc dùng **Đọc & xuất** và liên kết về đúng cảnh trong **Viết & sửa**, không thêm API. Phần ghi checklist P1 có lệnh lưu riêng, không gọi AI và không cần dữ liệu nhân vật.

| Thứ tự | Kết quả | Nghiệm thu bắt buộc |
|---|---|---|
| 1 · `feat/screenplay-version-diff` | So ID kịch bản, cặp ID cảnh và nguồn, ID khối, loại, tên người nói, chữ và thứ tự. | C1–C4, C6. Bắt đúng thay đổi khi hai tên cảnh trùng, dấu Việt khác, khối thêm/bỏ/đổi chỗ. Khác cấu trúc chỉ cho đọc riêng. |
| 2 · `feat/screenplay-version-comparison` | Chọn hai bản đã lưu, gồm bản nhập đã duyệt. | C1–C6. Đổi lời mẹ trong Vải đầu mùa, giữ động tác kéo ghế. Không đổi bản xuất, nháp hoặc vị trí đọc. Kiểm giới hạn cũ rồi kiểm lại giới hạn mới sau G1. |
| 3 · `feat/story-memory-view` | Đọc ý đồ, giới hạn, lựa chọn, câu hỏi mở từ đúng bản nguồn. | M1–M4. Nguồn mới không sửa lịch sử. Dự án nhập không có brief cho trạng thái trống. Không biến lời AI thành quyết định. |
| 4 · `feat/screenplay-change-impact` | Tìm chữ, tên người nói và liên kết nguồn. | I1–I4. Đổi nghề ở cảnh 1, tìm đúng chữ cũ tại cảnh 8. Nếu chỉ còn chi tiết gián tiếp, nêu giới hạn. Đổi phiên bản phải xóa kết quả cũ. |
| 5 · Checklist chỉ đọc | Tách **Đang làm**, **Của tôi** và **Cần xem**. Hiện tiến độ thật, nguồn và đích hợp lệ. | K1–K2 phần đọc. Tắt AI và Mực vẫn điều hướng được. |
| 6 · Việc cá nhân | Tác giả tạo việc ở cấp dự án hoặc gắn cảnh, khối. Đánh dấu **Xong** hoặc **Mở lại**. | R1 và K1a–K1b. Tải lại giữ đúng người, dự án và trạng thái. Lỗi ghi không ảnh hưởng nháp hay tiến độ hệ thống. |

**Điểm quyết định riêng cho G3** — Cho tác giả tìm một thay đổi trực tiếp và một liên hệ gián tiếp có đáp án. Đo số lần mở nhầm bản, thời gian, liên hệ bỏ sót và lý do. Nếu chỉ cần sửa điều hướng, thực hiện ở G2. Chỉ mở lưu quan hệ mới khi có ví dụ đã xác nhận mà tác giả cần giữ qua nhiều lần sửa và cách tìm hiện tại bỏ sót. Việc cá nhân vẫn triển khai được khi chưa có bằng chứng cần lưu quan hệ. Nếu tắt ghi checklist, G3 và G8a vẫn có thể tiếp tục khi đủ điều kiện riêng.

## 6. G3 · Nhân vật, thời gian và ý nghĩa của chi tiết

Thực hiện theo thứ tự dưới đây. Mỗi nhóm gồm hợp đồng dữ liệu → kiểm thử → giao diện và nghiệm thu. Thử đầu tiên trên một phim ngắn có hai nhân vật và hai cảnh cách xa nhau trong phim dài tổng hợp. Cho nhập thủ công, bỏ trống và thu hồi quyết định.

| Nhóm | Đầu ra tối thiểu | Phép kiểm để đi tiếp |
|---|---|---|
| 3.1 · Nguồn | Liên kết dự án, phiên bản, cảnh, khối, trích đoạn và trạng thái do tác giả xác nhận, đề xuất, chưa rõ hoặc đã thay thế. | T1. Sửa nguồn làm liên kết cần xem lại. Lịch sử đọc được. Không tự gắn lại theo tên hay số cảnh. |
| 3.2 · Character Bible | ID nhân vật, bí danh theo tuổi, mục tiêu, nhu cầu, nỗi sợ, niềm tin, hành vi, cách nói. Quan hệ có hướng theo người nghe, thời điểm và ngoại lệ. | T2. Phân biệt nhân vật, thân xác, ý thức, vai xã hội và tên in. Giữ cách xưng hô có chủ ý cả khi có người thứ ba. |
| 3.3 · Timeline và thông tin | Lưu thứ tự kể độc lập với thời gian sự kiện. Biểu diễn điều thực xảy ra, lời kể, điều từng người tin và điều khán giả đã thấy. Có thể chưa rõ thời điểm. | T3. Hồi tưởng không tự làm nhân vật biết trước. Đổi thứ tự kể chỉ đánh dấu các mốc lộ tin bị ảnh hưởng. |
| 3.4 · Setup & Payoff | Tác giả nối chi tiết, đạo cụ, lời hứa hoặc luật thế giới với lần gieo, nhắc, đánh lạc hướng, thu hồi hoặc cố ý bỏ ngỏ. | T4–T5. Xóa chi tiết đầu chỉ ra cảnh xa liên quan ngay cả khi khác chữ. Giữ ngoại lệ và kết mở. Không tự viết lại. |

**Dữ liệu** — Bắt đầu từ liên kết thủ công tối thiểu. Khi có thay đổi, lưu phiên bản mới với kiểm tra revision và chủ dự án. Bản cũ thiếu dữ liệu vẫn mở được. Không suy ngược sự thật từ lịch sử sửa. Khi khôi phục bản cũ, nạp đúng liên kết của bản đó. Cảnh bị xóa để lại tham chiếu cần xác nhận, tránh gắn sang cảnh trùng tên. Đo kích thước và chi phí lưu sau 20 lần sửa trước khi cho ghi trên phim dài.

**R1 và R3** — Tách lệnh lưu kịch bản, việc cá nhân, phản hồi cảnh báo và hồ sơ. Ghi theo phiên bản đã đọc, giữ nháp khi xung đột giữa hai tab. Phân biệt khóa nguyên văn, người nói, hành động và ý nghĩa. Kiểm các ràng buộc xác định được tại máy chủ khi áp dụng, kể cả hoàn tác. Nếu chưa thể xác minh ý nghĩa, yêu cầu tác giả xử lý trước khi ghi.

## 7. G4 · Hai quyết định nghiệm thu độc lập

**G4a** nghiệm thu cách chọn ngữ cảnh cho từng tác vụ. **G4b** đánh giá khả năng tìm thêm cảnh liên quan so với G2. G4b dùng G4a. Khi K3 chưa chạy hoặc không đạt, chỉ tắt phân tích ngữ nghĩa. G5 vẫn có thể đề xuất sửa tại cảnh tác giả chọn hoặc tìm trực tiếp nếu tác vụ đã qua G4a và các ca G5 tương ứng. Ma trận quyết định quy định cách dừng và mở lại.

<a id="pdf-v2-ai"></a>

### Điều kiện riêng để mở AI cho dự án nhập PDF v2

Tại [dev sau #921](https://github.com/thomasMinh1995/firstframe-ai/blob/015042d19868def8d90eb55c2c4dcacc1facb985/backend/app/api/routes/projects.py#L394-L399), `require_scene_ai` trả 422 `feature_ai_unavailable` cho cảnh nhập PDF v2. G1 chỉ giao nhập và biên tập thủ công. Giữ chặn ở API và UI ngay cả khi đã bật nhập PDF. Các dự án khác vẫn theo điều kiện G4–G5 bình thường.

1. **QA** xác nhận G1 đạt PDF1–PDF6 và cả hai lượt trên cùng SHA staging có #939, gồm kiểm lại P29–P31, an toàn P32, hồi quy P33–P34 và toàn trình. Sau đó kiểm hồi quy G2 trên bản dài và G3 về nguồn, quyền, khóa. Kiểm cả cảnh 61, 100, 101 và sát trần. Chạy ca PDF-AI với provider giả trước.
2. **Backend và AI** đề xuất cờ riêng mặc định tắt. Máy chủ kiểm chủ dự án, nguồn v2 đã duyệt, phiên bản, tác vụ, sự đồng ý gửi dữ liệu, model được phép và trần byte, token, thời gian, chi phí. Chỉ gửi đoạn cần thiết qua Context Manager. Loại PDF gốc và dòng chỉ lưu nguồn. Kiểm cả gọi trực tiếp, thử lại và tiếp tục.
3. **Sản phẩm** duyệt riêng phép đo cách ly trước khi mở cho người dùng. Trên PDF v2, kiểm PDF-AI1–3 và G4a theo tác vụ. Chỉ mở phân tích ngữ nghĩa sau K3 trên PDF v2. Áp dụng đề xuất cần thêm PDF-AI4, K4a–K4h và R1–R3. Chưa có quyền hoặc thiếu bằng chứng thì giữ chặn phần liên quan. Tắt cờ phải dừng gửi mới, vô hiệu kết quả chờ và giữ viết tay, lịch sử, xuất PDF.

### G4a · Context Manager theo tác vụ

**Điều kiện an toàn P0** — Dùng chung quy tắc chọn dữ kiện trong hợp đồng G2–G4. Kiểm theo phạm vi toàn phim, nhân vật, cảnh và khối. Quyết định đã khóa và quyền truy cập có hiệu lực trên mọi đường gọi, kể cả sửa câu và tiếp tục. Gợi ý có thể khác cách diễn đạt, nhưng cùng đích và cùng phiên bản phải dùng cùng quyết định bắt buộc. Ghi mã nguồn và lý do chọn để kiểm R2.

**Phạm vi đo** — Đo riêng Writer, Critic và các tác vụ sửa. Mỗi kết luận chỉ áp dụng cho tác vụ và loại dự án đã kiểm. Với Impact, kiểm bộ chọn nguồn trên dữ liệu cố định khi chưa bật phân tích ngữ nghĩa. Đo chất lượng danh sách cảnh riêng ở G4b.

**Nguồn cho Impact và sửa câu** — Ngưỡng G4a đề xuất cho mỗi tác vụ và loại dự án là 10/10 gói hợp lệ đúng nguồn và 5/5 ca dừng đúng lý do, không gọi model hoặc ghi kịch bản. Xác nhận lại trên tập riêng trước khi mở tác vụ phụ thuộc. Kiểm K3 ở G4b và duyệt câu ở G5 vẫn là hai quyết định riêng.

1. **Ghi đường cơ sở.** Đo [bộ giới hạn](../../../backend/app/application/screenplay_context.py) và [cách thu gọn hiện có](../../../backend/app/application/screenplay_writing.py). Trần 12.000 byte gồm chỉ dẫn và schema Gemini, 4.096 token đầu ra. Đo riêng từng đường viết cảnh, sửa khối, sửa một câu và tiếp tục. Không nâng trần trong thí nghiệm.
2. **Chọn dữ kiện bằng ID.** Giữ ý tác giả, cảnh đích, khối khóa, người nói, trạng thái vào, mốc dừng và hạn chế tiết lộ. Bổ sung liên kết xa đã xác nhận liên quan trực tiếp, mục tiêu, trở ngại, thay đổi cảm xúc, trạng thái đạo cụ và người nghe. Chỉ gửi điều cần biết ở cảnh này. Tách thông tin chỉ được kiểm ở bước sau khỏi phần gửi Writer.
3. **Thử ngoại tuyến.** Cho xem nguồn và lý do chọn mỗi mục. Khi vượt trần, bỏ mục tùy chọn theo thứ tự đã khóa, báo mục đã bỏ. Thiếu dữ kiện bắt buộc hoặc xung đột thì dừng trước gọi, chỉ rõ nguồn cần xử lý, vẫn viết tay được. Ghi số byte theo nhóm và phiên bản quy tắc, không ghi nội dung.
4. **Thử có kiểm soát.** So cách cũ và mới trên cùng model, dữ liệu và phạm vi. Khóa phiên bản ngữ cảnh trong lần tiếp tục. Đề xuất đến muộn chỉ gắn bản gốc. Qua T6–T7, R2 và điều kiện A/D theo tác vụ ở mục 4.3–4.4 của phiếu nghiệm thu mới đề nghị bật giới hạn. Khi không có tính năng mới, hành vi phim ngắn cũ phải giữ nguyên.

### G4b · Phân tích ảnh hưởng ngữ nghĩa

Chỉ thử khi tìm trực tiếp ở G2 bỏ sót liên hệ có đáp án. Đo trên cùng cặp phiên bản, tách cảnh đã đổi với cảnh có thể chịu ảnh hưởng. Kết quả chỉ đọc, có nguyên văn và căn cứ. Thử theo yêu cầu trước, tùy chọn sau lưu mặc định tắt. Khi K3 chưa đạt, ẩn kết quả ngữ nghĩa và giữ đường tìm trực tiếp. Lỗi quyền, phiên bản, nguồn hoặc khóa phải dừng mọi tác vụ bị ảnh hưởng, kể cả khi G4a trước đó đã đạt.

**Cảnh báo biên tập ở G4b và G5** — Tác giả có thể chọn Có chủ ý. FirstFrame lưu ngoại lệ cho đúng vấn đề, nguồn và đích. Khi căn cứ không đổi, rà lại không nhắc trùng. Khi căn cứ đổi, kiểm lại trước khi áp dụng ngoại lệ. Giữ lối **Mở lại**. Không dùng phản hồi này để bỏ qua khóa, lỗi dữ liệu hay điều kiện an toàn. Kiểm K4g ngay khi mở thao tác này. Khi G5 cho phép duyệt, kiểm thêm xung đột giữa hai tab.

## 8. G5 · Công cụ sáng tác theo nhu cầu

<a id="sentence-approval"></a>

### Duyệt từng câu

**Luồng duyệt chung** — Từ cảnh liên quan, tác giả chọn **Gợi ý sửa**, đọc nguyên văn, sửa trực tiếp đề xuất và chọn **Duyệt** hoặc **Bỏ qua** từng câu. Không thay câu khác dù cùng cảnh. Kiểm lại dự án, phiên bản, đích, người nói và khóa ngay trước khi ghi. Nếu thay đổi sau khi xem, giữ nháp và yêu cầu xem lại. Chỉ đưa câu đã sửa và duyệt sang G7 khi tác giả cho phép. Giữ [cơ chế duyệt và hoàn tác](../../../backend/app/api/routes/screenplays.py) hiện có làm điểm tích hợp.

[API hiện có](https://github.com/thomasMinh1995/firstframe-ai/blob/9b0d8481658ec5514a9a9b8ecdf43ac6df2e2435/backend/app/api/routes/screenplays.py#L327-L370) nhận và hoàn tác theo cảnh, phạm vi đề xuất có thể giới hạn theo khối. G5 cần kiểm riêng phần văn bản bên trong khối. Không coi thay cả cảnh là bằng chứng đã duyệt từng câu.

- **Đích** — Mỗi đề xuất có ID riêng, dự án, ID và phiên bản kịch bản, phiên bản quyết định, ID cảnh và khối, loại khối, người nói, nguyên văn khối và khoảng chọn trong khối. Dùng chỉ số điểm mã Unicode, bắt đầu từ 0, gồm đầu và loại cuối. Đối chiếu nguyên văn trước khi cắt. Khi tách câu mơ hồ, để tác giả chọn lại đoạn. Không ghép qua hai khối hoặc dò theo chữ trùng.
- **Ghi** — Gửi ID, phiên bản kỳ vọng, câu cuối đã xem và mã thao tác. Với đề xuất gắn cảnh báo, máy chủ kiểm phiên bản phản hồi và trạng thái còn mở trong cùng giao dịch ghi. Nếu tab khác đã chọn **Có chủ ý**, từ chối lệnh cũ, giữ nháp và không tạo mẫu học. Máy chủ dựng thay đổi từ bản nguồn, kiểm khóa và chỉ thay khoảng được duyệt. Giữ nguyên chữ ngoài khoảng, người nói, loại, ID và thứ tự. Đổi cấu trúc dùng quy trình duyệt riêng. Gửi lại cùng mã và nội dung chỉ ghi một lần. Nếu nguồn đã đổi, trả xung đột, giữ nháp và kiểm lại mọi đề xuất còn chờ theo quy tắc dưới đây.
- **Hoàn tác** — Chỉ đảo đúng thay đổi đã ghi, kiểm quyền, khóa, phiên bản và nội dung sau duyệt. Nếu không còn khớp, dừng và cho so lại. Không phục hồi cả cảnh đè lên sửa mới. Hủy hiệu lực mẫu G7 liên quan. Kiểm K4a–K4h trước khi cho ghi.

<a id="multi-scene-review"></a>

### Duyệt liên tiếp nhiều cảnh

1. **Trước khi duyệt** — Mỗi mục giữ ID, cảnh và khối, bằng chứng nguồn, phiên bản đã xem, câu AI gốc, nháp riêng và trạng thái. Tác giả có thể chọn **Để sau**. Mỗi lần xác nhận chỉ ghi một câu, không duyệt hàng loạt.
2. **Sau mỗi lần ghi** — Chỉ chuyển sang mục còn mở khi máy chủ xác nhận hoặc tra cứu được kết quả theo mã thao tác. Nếu chưa rõ đã ghi hay chưa, giữ nháp và tra cứu trước khi thử lại. Không tính hoàn tất hai lần.
3. **Kiểm những mục còn chờ** — Đối chiếu quyền, nguồn, quyết định, khóa, người nói, đích và nguyên văn với bản mới. Nếu toàn bộ căn cứ không đổi, giữ nháp và trình lại trên phiên bản mới cho tác giả duyệt. Không gửi lệnh cũ với số phiên bản mới. Nếu thay đổi hoặc thiếu căn cứ, đánh dấu **Cần xem lại**, khóa nút duyệt đến khi đối chiếu lại. Không tự sinh lại hoặc ghi đè phần tác giả sửa.
4. **Tiếp tục** — Sau tải lại, phục hồi các mục và nháp đã lưu đúng người, dự án. Hiện số cảnh còn mở và vị trí hợp lệ gần nhất. Tách mục **Có chủ ý**, đã duyệt và việc cá nhân khỏi số cảnh đang chờ. Sau hoàn tác, kiểm lại các mục liên quan theo cùng quy tắc. Ca kiểm xuyên suốt bao gồm hai tab và mười cảnh.

| Thứ tự | Trải nghiệm trong Workspace | Điều kiện bàn giao riêng |
|---|---|---|
| 5.1 · P1 · Dialogue & Subtext | Ở Viết & sửa, chọn đoạn và mục tiêu như giảm giải thích, đúng giọng, tăng hàm ý. Hiện câu gốc và phương án. Thay thoại bằng hành động cần tác giả chọn phạm vi có thể đổi loại khối. | T8. Không đổi người nói, lời khóa, xưng hô chủ ý hay điểm dừng. Không dịch chuyển lời sang cảnh khác. |
| 5.2 · P1 · Script Coverage | Tại Đọc & xuất, chọn bản đã lưu. Lập bản đồ cảnh và chuỗi nguyên nhân → lựa chọn → hệ quả. Trả về phần mở, chuyển biến, đoạn kết, chỗ thừa, bí mật, xung đột và vấn đề ưu tiên. | T9. Mỗi nhận xét có dẫn chứng mở được, tách lỗi với gợi ý và chưa chắc chắn. Báo số cảnh đã đọc. Không kết luận toàn phim khi còn thiếu. |
| 5.3 · P2 · Character Arc và Emotional Arc | Trong Dàn cảnh, xem mục tiêu, lựa chọn, hệ quả, quan hệ và cảm xúc trước/sau từng mốc của từng người hoặc nhóm. | T10. Phân biệt cảm xúc bên ngoài và bên trong, thời gian thực và thứ tự kể. Không ép cao trào hoặc gán số giả cho cảm xúc. |
| 5.4 · P2 · Director’s Pass | Mở rộng [gợi ý dàn dựng](../../../domains/short-film/prompts/scene_staging_prompt.md) sang cặp cảnh. Gợi ý cử chỉ, không gian, đạo cụ, âm thanh, chuyển động, nối hình, montage hoặc dựng xen kẽ. | T11. Nêu lý do và hai nguồn khi gợi ý nối cảnh. Giữ chỉ dẫn riêng đến khi tác giả nhận. Không thêm diễn viên, địa điểm hoặc thay kết thúc trái ý đồ. |

**Giới hạn của mô hình văn bản** — [Khối hiện tại](../../../backend/app/api/schemas/screenplays.py) gồm hành động và thoại. Trước tiên giữ nguyên nhãn V.O./O.S., tin nhắn, chỉ dẫn và vị trí trong nguồn. Thử metadata tùy chọn cho phương thức phát lời và nhóm cảnh xen kẽ, giữ nhãn hiển thị khi xuất. Nếu cần kiểu khối mới, tách kế hoạch tương thích nhập → sửa → lịch sử → PDF trước khi cho ghi. Không diễn giải tin nhắn thành lời nói khi tính thời lượng.

**Phản biện dài** — Tách khỏi Critic từng đoạn và kiểm tra trước in. Bắt đầu bằng mục lục cảnh từ dữ liệu đã lưu, nhóm theo chuỗi sự kiện, rồi đối chiếu các nhóm qua mốc nối và bằng chứng gốc. Khóa số lượt, byte, thời gian và chi phí trước khi chạy. Nếu thiếu ngân sách, cho chọn một chuỗi cảnh. Giữ báo cáo dở theo phiên bản và phạm vi. Không tự gọi một lượt cho mỗi cảnh của cả phim.

## 9. G6 · Quyết định model và phát hành

FirstFrame chọn cấu hình theo tác vụ và năng lực đã kiểm, không cố định một model cho toàn hệ thống. Đo từng tổ hợp tác vụ, model, phiên bản prompt và bộ chọn ngữ cảnh. Mực không tham gia định tuyến. Thực hiện theo giao thức đối chứng. Tách đường Gemini đã có khỏi thử nghiệm Claude mới. Giữ cấu hình nền khi chưa đủ cặp, chưa xác nhận nguồn, có lỗi nghiêm trọng hoặc chi phí vượt ngân sách. Không đưa yêu cầu sang provider khác khi lỗi. Chưa có căn cứ đưa vector database, agent tự sửa, vLLM hay fine-tuning vào đường triển khai chính.

## 10. G7 · Hồ sơ văn phong và ý đồ

Plan G7 phân biệt điều tác giả quyết định, mục họ đã sửa và điều AI suy ra. Chỉ dùng cho gợi ý trong dự án được phép. Người viết xem được câu làm căn cứ, sửa trực tiếp, xóa từng nhận định và tắt học. Qua H1–H5 và R4 trước khi đề nghị thử giới hạn.

## 11. G8 · Mực và hướng dẫn thích ứng

Plan G8 kế thừa tour Vải đầu mùa. G8a dùng trạng thái UI, G8b dùng đích hợp lệ của G2 hoặc G5, chỉ thêm đích ngữ nghĩa khi G4b đạt, G8c thử nhắc chủ động sau khi đo mức gián đoạn. Không phụ thuộc G7. Không dùng hành vi học thao tác làm dữ liệu văn phong.

**U5 · Critic ba nguồn** — Trước khi bật điều hướng này ở G8b, kiểm một góp ý có một đích sửa và hai đoạn đối chiếu. U5a chỉ dẫn đến nguồn tác giả chọn khi góp ý vẫn khớp. Quay lại phải giữ nguyên nháp và vị trí viết. U5b chặn toàn bộ điều hướng từ góp ý cũ ngay khi nháp thay đổi đầu vào của Critic. FirstFrame vẫn tự lưu theo cơ chế hiện hành. Mực không tạo thêm lượt ghi hay thay đổi lịch lưu. Chỉ tiếp tục khi FirstFrame xác minh lại đầy đủ và tác giả chọn lại. Chưa nghiệm thu U5. Kết quả mở góp ý của #927 chỉ là bằng chứng nền.

## 12. Dự toán và cách chia việc

Ước lượng ngày công cho một kỹ sư, gồm kiểm thử kỹ thuật. Phần mới là khoảng lập kế hoạch, chưa có số liệu vận tốc. Không tính chờ dịch vụ, quyền, review, người chấm, thử tác giả hay vòng sửa sau khi trượt. Không cộng các khoảng thành cam kết lịch.

| Phần | Dự toán | Khi nào cần tính lại |
|---|---:|---|
| G0 | 1–3 ngày rà và nghiệm thu, chưa gồm lỗi mới | Sau khi xác định lỗi đầu tiên hoặc trạng thái dịch vụ |
| G1 | 24–37 ngày là dự toán lịch sử P01–P18. P19–P27 đã tích hợp | Tính cả kiểm lại P29–P31, an toàn P32, hồi quy P33–P34, tập phim độc lập, thiết bị và staging. Tách công đo thời gian duyệt. P28 giữ quy tắc hiện tại |
| G2 | 3,5–6,5 ngày cho bốn PR nền, thêm 1–2 ngày cho checklist chỉ đọc. Chưa tính lưu việc cá nhân | Ước lượng phần ghi riêng sau khi xác định cách lưu, kiểm hai tab và phục hồi |
| G3 | 12–20 ngày nền, thêm 3–5 ngày cho phạm vi khóa và kiểm ghi | Sau thử lưu liên kết, xung đột, lịch sử và dung lượng |
| G4a và G4b | Giữ dự toán chung ban đầu 6–10 ngày nền, thêm 3–6 ngày cho hợp đồng và thử ảnh hưởng | Tách số công thực tế G4a theo tác vụ và G4b theo tập đo K3. Dự toán riêng cho PDF v2 |
| G5 | 15–26 ngày, lần lượt 3–5, 6–10, 3–6, 3–5 | Ước lượng riêng lưu ngoại lệ, nháp và kiểm lại nhiều cảnh sau K4e–K4h giả lập. Tách thay đổi kiểu khối nếu cần |
| G6 | 4–8 ngày chuẩn bị và đo, thêm 3–6 ngày nếu thử adapter Claude | Sau #355 và khi có ngân sách riêng |
| G7 | 6–10 ngày | Sau thử xóa, đổi ý, cách ly và kiểm chất lượng |
| G8 | 5–9 ngày cho G8a–b, 2–4 ngày thử G8c nếu cần | Sau kiểm tích hợp tour và đo gián đoạn |

**Khi được giao triển khai** — [Bảo toàn phần đang làm](#preserve-local) và xác minh lại SHA nền, issue, quyền và các thay đổi đang dở. Mỗi phần mới chia theo hợp đồng và fixture, kiểm hành vi, tích hợp UI, bằng chứng. Mỗi PR độc lập vào dev, tối đa 499 dòng thêm + xóa gồm test, khóa phụ thuộc và tài liệu. Ghi nhánh, Refs, phụ thuộc, dự toán và lệnh kiểm trước khi bắt đầu. Chỉ mở phần phụ thuộc sau khi phần trước đã tích hợp và đạt điều kiện. Không tự đóng issue còn thiếu thử nghiệm.

**Bàn giao** — Ghi trạng thái từng mốc và các ca chưa đạt theo phiếu nghiệm thu. Duyệt kỹ thuật, chất lượng, thử hạn chế và phát hành rộng là các quyết định riêng. Tắt chức năng mới phải giữ được đường đọc, sửa, lịch sử, xuất và tra kết quả đã ghi.
