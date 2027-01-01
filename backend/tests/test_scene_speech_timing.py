import json

import pytest
from test_projects import project_client  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401


@pytest.mark.parametrize(
    "instruction,expected_cues,beats",
    [
        (
            "Cha vừa lùi lại vừa nói. Dứt lời cha đặt thư. Dừng lúc thư chạm bàn.",
            ("bắt buộc kết bằng action", "không mất động tác"),
            [
                ("", "Cha lùi lại."),
                ("Cha", "Cha để ở đây nhé."),
                ("", "Cha đặt phong thư kín xuống bàn."),
            ],
        ),
        (
            "Con hỏi một câu. Dừng trước phản ứng của cha.",
            ("end on dialogue", "no reaction"),
            [("", "Cha đặt phong thư kín xuống bàn."), ("Con gái", "Cha muốn con đọc bây giờ ạ?")],
        ),
        (
            "Chỉ sau khi cha đặt thư, con mới kéo ghế. Dừng lúc ghế dừng.",
            ("actor, verb, object", "before/after", "end on action"),
            [("", "Cha đặt phong thư kín xuống bàn."), ("", "Con gái kéo ghế. Ghế dừng lại.")],
        ),
        (
            "Cha vừa lùi lại vừa hỏi một câu, con đáp một câu.",
            ("one dialogue block per turn", "no quoted speech", "no narration"),
            [
                ("", "Cha đặt thư lên bàn rồi lùi lại."),
                ("Cha", "Con cần thêm thời gian không?"),
                ("Con gái", "Dạ, con cần thêm chút nữa."),
            ],
        ),
    ],
)
def test_cut_and_block_rules_reach_scene_writer(writing, instruction, expected_cues, beats):  # noqa: F811
    from uuid import uuid4

    from app.api.schemas.screenplays import SceneWritingResult

    client, provider, project, _ = writing
    blocks = [
        {"kind": "dialogue" if speaker else "action", "speaker": speaker, "text": text}
        for speaker, text in beats
    ]
    provider.output = SceneWritingResult(scene={"heading": "NỘI. NHÀ — CHIỀU", "blocks": blocks})
    target = project["screenplay"]["scenes"][0]
    response = client.post(
        f"/api/projects/{project['id']}/screenplay-proposals",
        json={
            "revision": project["revision"],
            "request_id": str(uuid4()),
            "target_scene_id": target["id"],
            "instructions": instruction,
        },
    )
    (request,) = provider.requests
    assert json.loads(request.input_text)["author_request"] == instruction
    for cue in expected_cues:
        assert cue in request.instructions.lower()
    assert response.status_code == 200
    assert response.json()["screenplay"] == project["screenplay"]
    scene = response.json()["screenplay_proposals"][-1]["scene"]
    assert [(b["kind"], b["speaker"], b["text"]) for b in scene["blocks"]] == [
        (b["kind"], b["speaker"], b["text"]) for b in blocks
    ]


@pytest.mark.parametrize(
    "action,limit,scoped,language",
    [
        ("Mai ra dấu hỏi.", "Không thoại. Dừng trước phản ứng của An.", False, "Vietnamese"),
        ("Mai đặt sách lên bàn.", "Dừng trước phản ứng của An.", False, "Vietnamese"),
        ("Mai hỏi sau khi đặt sách.", "Dừng trước phản ứng của An.", True, "Vietnamese"),
        ("Mai hỏi sau khi đặt sách.", "Dừng trước phản ứng của An.", False, "English"),
    ],
)
def test_preserve_regular_scene_prompt(action, limit, scoped, language):
    from types import SimpleNamespace

    from app.application.screenplay_writing import PROMPT, _scene_prompt

    source = SimpleNamespace(action=action, keep_or_avoid=limit)
    assert _scene_prompt(source, "", scoped=scoped, language=language) == (
        PROMPT.read_text(encoding="utf-8"), False
    )


@pytest.mark.parametrize(
    "action,limit",
    [
        ("Tâm hỏi giá. Lan đáp trong lúc vẫn xếp sách.", "Dứt lời, Lan đặt sách xuống."),
        ("Lan gật đầu. Tâm hô tên Lan.", "Chỉ sau tiếng hô Lan mới đứng lên."),
        ("Tâm vừa lau kính vừa đếm thành tiếng.", "Cắt khi tay dừng."),
        ("Tâm nói nhỏ.", "Ngừng ngay sau lời Tâm."),
        ("Lan tiếp tục vặn dây trong khi Tâm dặn Lan.", "Một câu của Tâm."),
        ("Tâm trả lời rồi rời đi.", "Nói xong mới đi."),
        ("Tâm vẫn gấp áo suốt lời mời.", "Kết ở lời mời."),
    ],
)
def test_writer_checks_spoken_turns_and_gestures(action, limit):
    from types import SimpleNamespace

    from app.application.screenplay_writing import _scene_prompt

    source = SimpleNamespace(action=action, keep_or_avoid=limit)
    prompt, timed = _scene_prompt(source, "", scoped=False, language="Vietnamese")
    assert timed
    assert action not in prompt
    assert "đủ lượt" in prompt
    assert "người nói" in prompt
    assert "động tác đang diễn ra" in prompt
    assert "no quoted speech" in prompt and "no narration" in prompt


@pytest.mark.parametrize("limit", ["Không có lời thoại.", "Không ai nói.", "Im lặng hoàn toàn."])
def test_silent_timing_never_requests_spoken_examples(limit):
    from types import SimpleNamespace

    from app.application.screenplay_writing import _scene_prompt

    source = SimpleNamespace(action="Trong lúc An ra dấu hỏi, Vy đứng yên.", keep_or_avoid=limit)
    prompt, _ = _scene_prompt(source, "", scoped=False, language="Vietnamese")
    assert '"kind":"dialogue"' not in prompt
    assert "đủ lượt" not in prompt


@pytest.mark.parametrize(
    "action,limit,paired",
    [
        ("An vừa viết vừa hỏi Vy.", "Dừng trước câu trả lời của Vy.", False),
        ("Vy hỏi giờ. An vẫn viết trong lúc đáp.", "Dừng khi An ngẩng đầu.", True),
    ],
)
def test_question_template_only_for_explicit_exchange(action, limit, paired):
    from types import SimpleNamespace

    from app.application.screenplay_writing import _scene_prompt

    source = SimpleNamespace(action=action, keep_or_avoid=limit)
    prompt, timed = _scene_prompt(source, "", scoped=False, language="Vietnamese")
    assert timed and "{question}" not in prompt
    assert prompt.count('"kind":"dialogue"') == (2 if paired else 1)


@pytest.mark.parametrize(
    "action,limit,turns",
    [
        ("Lý hỏi còn đợi không. Sen vừa móc len vừa đáp là có. Dứt lời Sen cắt sợi len.",
         "Dừng khi sợi len đứt.", 2),
        ("Tùng vừa bước vừa dặn Hà kéo rèm. Nghe xong Hà mới kéo.",
         "Kết lúc rèm khép kín.", 1),
        ("An vừa vỗ tay vừa hô. Chỉ sau tiếng hô, Linh mới buông tay.",
         "Cắt đúng khi Linh buông tay.", 1),
        ("An hỏi có buông không. Hà vừa kéo vừa đáp. Sau câu trả lời Hà mới thả dây.",
         "Dừng ở sợi dây chạm sàn.", 2),
        ("Bình vừa quét sân vừa nói. Sau đó Bình dựng chổi.",
         "Kết cảnh ngay lúc chổi chạm tường.", 1),
    ],
)
def test_after_speech_cut_requires_final_action(action, limit, turns):
    from types import SimpleNamespace

    from app.application.screenplay_writing import _scene_prompt

    source = SimpleNamespace(action=action, keep_or_avoid=limit)
    prompt, timed = _scene_prompt(source, "", scoped=False, language="Vietnamese")
    assert timed and "bắt buộc kết bằng action" in prompt
    assert "bỏ action cuối" not in prompt
    assert "đúng người" in prompt and "không mất động tác" in prompt
    assert action not in prompt and limit not in prompt
    sample = [json.loads(line) for line in prompt.splitlines() if line.startswith('{"kind"')]
    assert [b["kind"] for b in sample] == ["dialogue"] * (turns - 1) + ["action", "dialogue", "action"]
    assert sample[-1]["speaker"] == ""


@pytest.mark.parametrize(
    "action,limit,edit",
    [
        ("Mai vừa giặt vừa nói. Nói xong Mai treo áo.", "Dừng khi áo lên móc.", "Kết ở lời Mai."),
        ("Mai vừa giặt vừa hỏi.", "Dừng trước câu trả lời của Hải.", ""),
        ("Mai hỏi, Hải vừa đi vừa đáp.", "Kết ở câu đáp của Hải.", ""),
        ("Mai vừa nói vừa kéo rèm. Dứt lời Mai thả tay.", "Không dừng khi rèm chạm sàn.", ""),
        ("Mai vừa hát vừa nói.", "Dừng khi Mai nói xong.", ""),
        ("Hải buông rèm sau khi đèn tắt.", "Không thoại. Kết lúc rèm chạm sàn.", ""),
        ("Hải vừa vẽ vừa nói.", "Cắt trước phản ứng của Mai.", ""),
    ],
)
def test_after_speech_cut_does_not_force_an_extra_action(action, limit, edit):
    from types import SimpleNamespace

    from app.application.screenplay_writing import _scene_prompt

    source = SimpleNamespace(action=action, keep_or_avoid=limit)
    prompt, _ = _scene_prompt(source, edit, scoped=False, language="Vietnamese")
    assert "bắt buộc kết bằng action" not in prompt
