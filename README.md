# Firstframe

Viết kịch bản phim ngắn từ một khoảnh khắc đời thường.<br>
Turn an everyday moment into a short film screenplay.

[Tiếng Việt](#tiếng-việt) · [English](#english) · [Chạy trên máy / Run locally](#local)

![Vải đầu mùa — Từ trang chủ đến sửa lời thoại và xuất PDF / From the homepage to a dialogue edit and PDF export](docs/assets/vai-dau-mua.gif)

*22 giây trên giao diện thật với dữ liệu mẫu. Một số bước được rút gọn.*<br>
*22 seconds in the app with sample data. Some steps are condensed.*

## Tiếng Việt

### Vải đầu mùa

Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua.
Hai túi vải kéo lệch ghi đông nên cậu dắt xe về.
Khi Huy đặt vải lên bàn, mẹ thấy vết hằn trên tay cậu và kéo ghế lại gần.

> **Bản đầu** — “Mẹ cảm ơn con đã đi mua vải.”<br>
> **Sau khi sửa** — “Ngồi xuống ăn với mẹ đi.”

Câu mới cho mẹ một lý do để kéo ghế. Người xem tự nhận ra bà thương con.

### Viết thử một cảnh

Nếu chưa biết làm gì tiếp theo, mở trợ lý để xem gợi ý hoặc chọn **Xem tour 7 bước**.
1. Trên trang chủ, chọn **Bắt đầu viết** → **Dự án mới**.
2. Trong **Chất liệu**, kể lại khoảnh khắc trên. Bạn có thể đặt tên phim và chọn thời lượng từ 2 đến 7 phút.
3. Chọn **Cùng làm rõ ý tưởng**, rồi **Tạo khung truyện**. Đọc đề xuất và chọn **Dùng khung này** nếu thấy phù hợp.
4. Trong **Dàn cảnh**, thêm cảnh bếp nhà Huy. Ghi lại hành động của hai mẹ con và lưu dàn cảnh.
5. Mở **Viết & sửa**, chọn cảnh bếp, thêm lời thoại của mẹ rồi thử thay câu đầu bằng câu thứ hai. Lưu kịch bản.
6. Mở **Đọc & xuất PDF**, đọc lại phiên bản bạn muốn giữ rồi chọn **Chọn bản đã đọc & tải PDF**.

## English

### Vải đầu mùa · The first lychees of the season

Huy’s mother mentions a craving for the season’s first lychees.
He cycles to the market and buys so many that the bags pull his handlebars sideways.
He walks the bike home. As he sets the bags down, his mother notices the marks on his hands and pulls up a chair.

> **First draft** — “Thank you for getting the lychees for me.”<br>
> **Revision** — “Sit down and have some with me.”

The invitation gives her a reason to pull up the chair. The audience can see how much she cares.

### Try writing the scene

For help with the next step, open the workspace assistant or select **Xem tour 7 bước** for a guided walkthrough.
1. On the homepage, select **Bắt đầu viết** (Start writing), then **Dự án mới** (New project).
2. Describe the moment under **Chất liệu**. You can name the film and set a target length of 2–7 minutes.
3. Choose **Cùng làm rõ ý tưởng**, then **Tạo khung truyện**. Review the proposed story plan and select **Dùng khung này** to use it.
4. In **Dàn cảnh**, add the kitchen scene. Describe what Huy and his mother do, then save the outline.
5. Open **Viết & sửa**, select the scene and add the mother’s line. Try the revision above and save the script.
6. Open **Đọc & xuất PDF**, review the version you want and select **Chọn bản đã đọc & tải PDF** to download it.

<a id="local"></a>
## Chạy trên máy / Run locally

Cài Python, Node.js và Ollama. Chạy Ollama rồi tải mô hình bằng `ollama pull qwen2.5:3b`.<br>
Install Python, Node.js and Ollama. Start Ollama and run `ollama pull qwen2.5:3b`.

Từ thư mục gốc, mở hai cửa sổ dòng lệnh. Các lệnh dưới đây dùng cấu hình mặc định của bản cài mới trên macOS hoặc Linux.<br>
Open two terminals at the repository root. These commands assume a fresh checkout on macOS or Linux with default settings.

**1 · Máy chủ / Backend**

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
AUTH_MODE=local CORS_ORIGINS=http://127.0.0.1:3000 uvicorn app.main:app --host 127.0.0.1 --no-proxy-headers
```

**2 · Giao diện / Frontend**

```sh
cd frontend
npm ci
NEXT_PUBLIC_AUTH_MODE=local NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000 npm run dev -- --hostname 127.0.0.1
```

Mở [Firstframe](http://127.0.0.1:3000) trên máy của bạn. Chỉ dùng chế độ local trên máy cá nhân.<br>
Open [Firstframe](http://127.0.0.1:3000) in your browser. Use local mode only on your own machine.

[Đăng nhập Google / Google sign-in](docs/setup/google-login-release.md) · [Triển khai / Staging](deploy/staging/README.md)
