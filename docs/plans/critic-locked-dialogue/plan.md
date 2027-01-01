# PR 6 · Bảo vệ lời thoại cuối trong Story Plan Critic

**Sau #1017** · Giữ nguyên kết quả #999 bên dưới. Dùng [đối chứng theo SHA](../verify-story-to-pdf-p0/next-p0.md#g0-behavior-v7) để phân biệt câu hỏi đủ căn cứ, đề xuất sai phải chặn và trường hợp được phép sửa.

**Tích hợp #999 · `95ff2385`** · [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53117503138) đạt. Dùng [phiếu G0](../verify-story-to-pdf-p0/next-p0.md#g0-repair-1003) để chấm nhận xét mới, tách khỏi phát lại. Giữ #969 mở.

Sau #975, nhánh fix/critic-locked-dialogue từ dev tại 183ed0f00ecf2f03ea52dccaf642f0bcb493b05f.
Một PR độc lập dưới 499 dòng. Refs #969.

1. Tái hiện hai góp ý đổi câu cuối khi chọn quy ước xưng hô và bỏ nhận xét cụ thể.
2. Kiểm đề xuất theo ràng buộc câu cuối riêng. Chỉ công bố lỗi xưng hô có căn cứ.
3. Giữ kiểm nguồn và ID, kiểm phục hồi nguyên văn, người nói, người nghe và lời đáp.
4. Chạy pytest liên quan, phát lại hai bản lưu ngoại tuyến, kiểm frontend và CI.
   Không sửa bản lưu, gọi dịch vụ AI, đổi Semantic Review hay triển khai. Dừng trước merge.

## Bằng chứng ngoại tuyến

- Trước khi sửa trên 183ed0f, 12 ca đỏ vì thiếu ReviewEvidenceError và 2 đối chứng qua.
- Đồng bộ #991 tại a534bd0d2a6708f094b9d3d1b5f0746cd6b5444c. Đối chiếu cả 28 ca trên mã nguồn sạch của SHA này, 20 đỏ cùng nguyên nhân và 8 xanh. #993 không đổi backend.
- Sau sửa, cả 28 ca xanh và 297 ca liên quan xanh. Dùng SQLite tạm và provider giả.
- Phát lại hai nhánh đã lưu với kết nối bị chặn. Hai bản gốc vẫn bị từ chối lần lượt vì invalid_quote và invalid_card. Cả hai biến thể nhận xét chung chung bị từ chối vì unsafe_suggestion.
- Đây là bộ kiểm theo mẫu câu, chưa đo độ bao phủ trên dữ liệu độc lập. Giữ #969 mở để nghiệm thu.
