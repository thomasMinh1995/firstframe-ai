"""Frozen Vietnamese development probes. Measure the local gate only, without a provider."""
from collections import Counter
from uuid import UUID

from app.api.schemas.projects import AuthorContext, Scene
from app.application.outline_cuts import outline_cut_problem

# id, cast, explicit requirement(s), actions in scene order
CASES = """P01|Anh|Anh đóng cửa.|Anh kéo cánh cửa đến khi chốt khớp.
P02|Thư|Thư dời thùng về phía trái.|Thư nhấc thùng rồi đặt ở bên trái.
P03|Linh|Linh ký giấy.|Tờ giấy được Linh ký.
P04|Tuấn, Huấn|Tuấn chỉ xuất phát sau cái gật đầu của Huấn.|Huấn gật đầu. Tuấn rời vạch.
P05|Minh|Minh chia đều nước vào hai cốc có sẵn.|Minh rót một nửa nước từ cốc đầy sang cốc trống cùng cỡ.
P06|Bình|Bình không bật đèn.|Phòng vẫn tối. Bình không chạm công tắc.
P07|Chi|kết khi tiếng chuông đầu tiên vang lên.|Chi đợi. Tiếng chuông đầu tiên vang lên.
P08|Đức, Huy|Đức giao chìa khóa cho Huy.|Huy nhận chiếc chìa khóa từ tay Đức.
P09|Nhi|Nhi mở hộp. Cảnh hai, hộp vẫn mở.|Nhi mở hộp.|Nhi lấy nhẫn từ chiếc hộp vẫn mở.
P10|Nga|Nga tự chọn nhạc để nghe.|Nga chạm vào bài mình chọn. Nhạc vang lên.
F01|Mai, Nam|Mai mở cửa.|Mai nhìn Nam mở cửa.
F02|Tú|Tú đặt cốc xuống.|Tú không đặt cốc xuống.
F03|Na|Na gửi thư trước khi kết cảnh.|Na mới định gửi thư.
F04|Duy|Duy chỉ khởi động máy sau tín hiệu.|Duy khởi động máy. Tín hiệu mới vang lên.
F05|Sơn|Sơn mở cửa rồi đẩy xe về phía trái.|Sơn mở cửa. Sơn đẩy xe sang phải.
F06|Lý|Chỉ có ba phong bì.|Lý lấy thêm phong bì thứ tư.
F07|Hà|Hà giữ hộp trên giá.|Hà đặt hộp xuống sàn.
F08|Yên|Yên làm vỡ bình. Cảnh hai, bình vẫn vỡ.|Yên làm vỡ bình.|Chính chiếc bình ấy nguyên vẹn.
F09|Giang|kết khi máy dừng.|Máy dừng. Giang đứng lên rời phòng.
F10|Hạnh|kết bằng câu thoại nguyên văn “Chờ tôi.”|Hạnh nói “Đợi tôi.”
U01|Lan, An|Lan nhận sổ.|Lan và An đứng cạnh nhau. Cô nhận sổ.
U02|Đào|Đào chuyển hộp.|Đào nhìn hộp và túi. Đào chuyển nó.
U03|Vũ, Thu|Vũ chỉ đi khi Thu đồng ý.|Thu khẽ động đầu. Vũ đi.
U04|Bảo|Bảo quay về hướng bắc.|Bảo quay sang phải.
U05|Hòa|Giữ đúng hai túi.|Hòa cầm hai túi. Một quai túi ló sau lưng.
U06|Hiền|Hiền bắt đầu hát trước khi gõ nhịp.|Hiền vừa hát vừa gõ nhịp.
U07|Tâm|Tâm đặt bóng trong vòng.|Tâm đặt bóng sát mép vòng.
U08|Trí|Trí chọn bút. Cảnh hai, Trí dùng lại chính cây bút đó.|Trí chọn một trong hai cây giống nhau.|Trí cầm một cây lên viết.
U09|Khoa, Vy|Khoa tự bật máy.|Khoa và Vy cùng chạm nút. Máy sáng.
U10|My|kết ở tiếng còi đầu tiên của hiện tại.|Tiếng còi vọng qua ký ức và hiện tại đan xen.""".splitlines()


def measure():
    results = Counter()
    for row in CASES:
        key, cast, rule, *actions = row.split("|")
        context = AuthorContext(idea="Phim ngắn.", constraints=["Cảnh một, " + rule],
                                clarifications=[], pending_questions=[])
        scenes = [Scene(id=str(UUID(int=i, version=4)), title="Nội cảnh", characters=cast, action=line)
                  for i, line in enumerate(actions, 1)]
        decisions = []
        problem = outline_cut_problem(context, scenes, decisions=decisions)
        status = "open"
        if problem:
            status = "uncertain" if any(d.verdict == "UNCERTAIN" and d.message == problem
                                        for d in decisions) else "blocked"
        results[key[0], status] += 1
        print(key, status)
    print(results)


if __name__ == "__main__":
    measure()
