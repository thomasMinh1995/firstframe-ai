# Firstframe

Viết kịch bản phim ngắn từ một khoảnh khắc đời thường, sửa từng câu thoại và xuất PDF.<br>
Turn an everyday moment into a short film screenplay, revise the dialogue and export a PDF.

[Tiếng Việt](#tiếng-việt) · [English](#english) · [Chạy trên máy / Run locally](#local)

![Vải đầu mùa — Nhập ý tưởng, sửa lời thoại và tải PDF / Enter an idea, revise a line and download the PDF](docs/assets/vai-dau-mua.gif)

*22 giây trên giao diện thật với dữ liệu mẫu. Một số bước được rút gọn.*<br>
*22 seconds in the app with sample data. Some steps are condensed.*

## Tiếng Việt

### Vải đầu mùa

Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua. Hai túi vải kéo lệch ghi đông nên cậu dắt xe về.
Huy đặt vải lên bàn, quai túi vẫn hằn trên tay. Mẹ kéo ghế bên cạnh mình.

> **Bản đầu** — “Mẹ cảm ơn con đã đi mua vải.”<br>
> **Sau khi sửa** — “Ngồi xuống ăn với mẹ đi.”

Lời mời của mẹ đi cùng động tác kéo ghế. Chỉ một câu, người xem đã hiểu bà muốn con ở lại.

### Viết thử cảnh bếp

1. Chọn **Dự án mới**. Trong **Chất liệu**, nhập ý tưởng trên và đặt tên dự án là *Vải đầu mùa*.
2. Chọn **Cùng làm rõ ý tưởng**. Trả lời các câu hỏi rồi chọn **Tạo story plan**. Nếu bỏ qua câu nào, chọn **Tạo story plan với phần còn để mở**. Bạn có thể sửa trực tiếp bản đầu tiên.
3. Trong **Dàn cảnh**, chọn **Bắt đầu dàn cảnh từ bản đã chọn** rồi **Tự thêm cảnh**. Đặt tên cảnh *NỘI. BẾP NHÀ HUY – TRƯA*, mô tả diễn tiến và chọn **Lưu bản dàn cảnh để viết tiếp**.
4. Vào **Viết & sửa**, chọn **Bắt đầu viết từ bản dàn cảnh này** rồi mở cảnh bếp. Viết hành động rồi nhấn Enter.
5. Chọn **Nhân vật**, gõ “MẸ” rồi nhấn Enter để viết lời thoại. Thử thay câu đầu bằng câu thứ hai.
6. Chọn **Lưu kịch bản**. Khi thấy **Đã lưu**, vào **Đọc & xuất**, đọc lại phiên bản mong muốn rồi chọn **Chọn bản đã đọc & tải PDF**.

## English

### Vải đầu mùa · The first lychees of the season

Huy’s mother mentions a craving for the season’s first lychees. He cycles to the market.
The bags pull his handlebars sideways, so he walks the bike home.
Huy sets the bags on the table. The handles have left marks on his hands. His mother pulls up a chair beside her.

> **First draft** — “Thank you for getting the lychees for me.”<br>
> **Revision** — “Sit down and have some with me.”

The invitation and the gesture work together. We can tell she wants him to stay.

### Write the kitchen scene

1. Select **Dự án mới** (New project). Under **Chất liệu**, enter the idea above and name the project *Vải đầu mùa*.
2. Select **Cùng làm rõ ý tưởng**. Answer the questions and select **Tạo story plan**. If you skip any, select **Tạo story plan với phần còn để mở**. You can edit the first plan directly.
3. In **Dàn cảnh**, select **Bắt đầu dàn cảnh từ bản đã chọn**, then **Tự thêm cảnh**. Name the scene *NỘI. BẾP NHÀ HUY – TRƯA*, describe what happens and select **Lưu bản dàn cảnh để viết tiếp**.
4. In **Viết & sửa**, select **Bắt đầu viết từ bản dàn cảnh này** and open the kitchen scene. Write the action and press Enter.
5. Select **Nhân vật** (Character), type “MẸ” and press Enter to write her line. Try the revision above.
6. Select **Lưu kịch bản**. Once you see **Đã lưu** (Saved), open **Đọc & xuất**, review your chosen version and select **Chọn bản đã đọc & tải PDF**.

<a id="local"></a>
## Chạy trên máy / Run locally

Cài Python 3.13, Node.js 24 và Ollama. Với bản cài mới, mở Ollama rồi chạy `ollama pull qwen2.5:3b`.<br>
Install Python 3.13, Node.js 24 and Ollama. For a fresh checkout, start Ollama and run `ollama pull qwen2.5:3b`.

Mở hai cửa sổ dòng lệnh tại thư mục gốc dự án trên macOS hoặc Linux.<br>
Open two terminals at the project root on macOS or Linux.

**1 · Máy chủ / Backend**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --host 127.0.0.1
```

**2 · Giao diện / Frontend**

```bash
cd frontend
npm ci
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000 npm run dev -- --hostname 127.0.0.1
```

Mở [Firstframe](http://127.0.0.1:3000) và chọn **Hướng dẫn sử dụng** để xem 7 bước. Bản này chạy trên máy cá nhân, không yêu cầu đăng nhập.<br>
Open [Firstframe](http://127.0.0.1:3000) and select **Hướng dẫn sử dụng** for a seven-step tour. This version runs locally without sign-in.
