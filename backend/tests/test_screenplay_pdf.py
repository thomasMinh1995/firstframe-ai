from copy import deepcopy
from io import BytesIO
from re import findall
from unicodedata import normalize
from uuid import uuid4

import pytest
from PIL import Image
from pypdf import PdfReader
from test_authentication import bearer, screenplay_sketch_request, signed_in, sketch_events
from test_draft_runs import drafting, begin, complete
from test_projects import project_client
from test_screenplay_selection import written, select
from test_screenplays import block, edit
from app.api.routes import projects, scene_sketches
from app.application import screenplay_pdf


@pytest.mark.parametrize("film", ["Chiếc ô cũ", ""])
def test_first_scene_titles_follow_the_frozen_source(project_client, film):
    from test_projects import payload
    from test_scene_outline import update
    from test_screenplays import start

    client, provider = project_client
    project = client.post("/api/projects").json()
    url = f"/api/projects/{project['id']}"
    heading = "NỘI. TIỆM XE – NGÀY"
    action = "Lan mở ô."
    draft = {"title": film, "logline": "", "sections": [
        {"title": name, "purpose": "", "content": action if i == 0 else ""}
        for i, name in enumerate(("Beginning", "Middle", "Ending"))]}
    saved = client.put(url, json={**payload(project), "title": "Hồ sơ Lan",
                                  "idea": "Lan mang ô về tiệm.", "draft": draft}).json()
    outline = client.post(url + "/scene-outline", json={"revision": saved["revision"]}).json()
    scene = {"id": str(uuid4()), "title": "", "action": action}
    blank = client.put(url, json=update(outline, [scene])).json()
    assert blank["scene_handoff"] is None
    named = client.put(url, json=update(blank, [{**scene, "title": heading}])).json()
    script = start(client, named).json()
    body = edit(script)
    body["screenplay"]["scenes"][0]["blocks"] = [block(text=action)]
    written_project = client.put(url, json=body).json()
    selected = select(client, written_project)[0].json()
    first = exported(client, selected).content
    renamed = client.put(url, json={**payload(selected), "draft": {**draft, "title": "Tên mới"}}).json()
    latest = select(client, renamed)[0].json()
    assert exported(client, latest, selected["screenplay_handoff"]["id"]).content == first
    for content in (first, exported(client, latest).content):
        pdf = PdfReader(BytesIO(content))
        text = "\n".join(page.extract_text() for page in pdf.pages)
        assert pdf.metadata["/Title"] == film
        assert text.count(heading) == 1 and action in text
        assert text.splitlines() == ["1", *([film] if film else []), heading, action]
        assert "Tên mới" not in text and "Hồ sơ Lan" not in text
        assert "Cảnh mới" not in text and "Dự án chưa đặt tên" not in text
    assert not provider.requests


def exported(client,p,selection=None):
    return client.get(f"/api/projects/{p['id']}/screenplay-selections/{selection or p['screenplay_handoff']['id']}/pdf")


def test_export_selected_snapshot_is_offline_immutable_and_deterministic(written):
    client,provider,p=written
    p=select(client,p)[0].json();original=deepcopy(p);calls=len(provider.requests)
    result=exported(client,p);assert result.status_code==200,result.text
    assert result.headers['content-type']=='application/pdf'
    assert result.headers['cache-control']=='no-store'
    assert result.headers['content-disposition'].endswith(p['screenplay_handoff']['id']+'.pdf"')
    pdf=PdfReader(BytesIO(result.content));text='\n'.join(page.extract_text() for page in pdf.pages)
    assert pdf.metadata.title==p['screenplay']['source_outline']['source']['draft']['title']
    assert 'Cha đặt thư.' in text and 'Không sao đâu cha ạ…' in text
    assert text.index('Cha đặt thư.') < text.index('Không sao đâu cha ạ…')
    assert 'Con gái' in text
    for page in pdf.pages:
        fonts=page['/Resources']['/Font'].get_object()
        assert any('/FontFile2' in font.get_object().get('/FontDescriptor',{}).get_object() for font in fonts.values() if font.get_object().get('/FontDescriptor'))
    data=edit(p);data['title']='Tên dự án mới không dùng';data['draft']['title']='Tên plan mới không dùng'
    data['screenplay']['scenes'][0]['blocks'][0]['text']='Nội dung mới không dùng'
    p=client.put(f"/api/projects/{p['id']}",json=data).json()
    assert exported(client,p).content==result.content
    assert client.get(f"/api/projects/{p['id']}").json()==p
    assert len(provider.requests)==calls
    history=next(v for v in p['screenplay_versions'] if v['screenplay']==original['screenplay'])
    p=select(client,p,history['id'])[0].json()
    assert exported(client,p).content==result.content
    assert exported(client,p,original['screenplay_handoff']['id']).content==result.content


def test_long_dialogue_repeats_speaker_and_keeps_vietnamese_and_literal_markup(written):
    client,_,p=written
    data=edit(p);scene=data['screenplay']['scenes'][1]
    scene['blocks'][0]['speaker']='Mẹ'
    scene['blocks'][0]['text']=normalize('NFD','Đừng vội, mẹ vẫn ở đây. ')*180+'<giữ nguyên & kết mở>'
    p=client.put(f"/api/projects/{p['id']}",json=data).json();p=select(client,p)[0].json()
    result=exported(client,p);assert result.status_code==200,result.text
    pages=PdfReader(BytesIO(result.content)).pages
    assert len(pages)>2
    assert 'Mẹ' in pages[0].extract_text(), 'long first block must use remaining space on the first page'
    for page in pages:
        text=page.extract_text()
        if 'Đừng' in text or '<giữ' in text:
            assert 'Mẹ' in text
        assert '\ufffd' not in text and '\u25a0' not in text
    text=' '.join(page.extract_text() for page in pages)
    assert 'Đừng vội, mẹ vẫn ở đây.' in text
    assert '<giữ nguyên & kết mở>' in text
    assert client.get(f"/api/projects/{p['id']}").json()==p


def test_missing_title_uses_only_snapshot_and_neutral_filename(written):
    client,_,p=written;p=select(client,p)[0].json()
    store=projects.get_project_store();raw=store.get(p['id'])
    raw['screenplay_selections'][0]['screenplay']['source_outline']['source']['draft']['title']=''
    store.save(raw,raw['revision']);p=client.get(f"/api/projects/{p['id']}").json()
    result=exported(client,p);assert result.status_code==200
    assert 'filename="screenplay-' in result.headers['content-disposition']
    assert not PdfReader(BytesIO(result.content)).metadata.title
    assert p['title'] not in PdfReader(BytesIO(result.content)).pages[0].extract_text()


def test_unknown_selection_and_export_failure_do_not_write(written,monkeypatch):
    client,_,p=written;p=select(client,p)[0].json()
    assert exported(client,p,str(uuid4())).status_code==404
    other=client.post('/api/projects').json()
    assert exported(client,other,p['screenplay_handoff']['id']).status_code==404
    def fail(_):raise OSError('Missing bundled font')
    monkeypatch.setattr(screenplay_pdf,'render_pdf',fail)
    assert exported(client,p).status_code==503
    assert client.get(f"/api/projects/{p['id']}").json()==p


def test_unsupported_glyph_is_reported_without_silent_replacement(written):
    client,_,p=written;data=edit(p)
    data['screenplay']['scenes'][0]['blocks'][0]['text']='Ký tự chưa hỗ trợ \U0001fae0'
    p=client.put(f"/api/projects/{p['id']}",json=data).json();p=select(client,p)[0].json()
    assert exported(client,p).status_code==422
    assert client.get(f"/api/projects/{p['id']}").json()==p


def test_idea_to_reviewed_draft_to_selected_pdf(drafting):
    client,providers,p,base,url,body=begin(drafting)
    run,candidate=complete(client,url)
    p=client.post(url+'/adopt',json={'revision':p['revision'],'candidate_revision':candidate['revision']}).json()
    assert p['screenplay_reviews']
    calls=[len(provider.requests) for provider in providers]
    p=select(client,p)[0].json()
    response=exported(client,p)
    assert response.status_code==200,response.text
    assert PdfReader(BytesIO(response.content)).pages
    assert [len(provider.requests) for provider in providers]==calls
    assert client.get(f"/api/projects/{p['id']}").json()==p


def test_bundled_fonts_cover_complete_vietnamese_alphabet():
    from reportlab.pdfbase import pdfmetrics
    screenplay_pdf.fonts()
    for name in ('Screenplay','ScreenplayBold'):
        glyphs=pdfmetrics.getFont(name).face.charToGlyph
        assert all(n in glyphs for n in [ord('đ'),ord('Đ'),*range(0x1ea0,0x1efa)])


def test_actual_missing_font_returns_recoverable_error(written,monkeypatch,tmp_path):
    client,_,p=written;p=select(client,p)[0].json()
    monkeypatch.setattr(screenplay_pdf,'__file__',str(tmp_path/'app/application/screenplay_pdf.py'))
    screenplay_pdf.fonts.cache_clear()
    try:
        response=exported(client,p)
        assert response.status_code==503,response.text
        assert client.get(f"/api/projects/{p['id']}").json()==p
    finally:
        screenplay_pdf.fonts.cache_clear()


def test_multiline_speaker_is_drawn_as_separate_lines():
    screenplay_pdf.fonts()
    block=screenplay_pdf.ScriptText('Con vẫn ở đây.',speaker='Con gái\n(nhỏ giọng)')
    block.wrap(450,700)
    assert block.labels==['Con gái','(nhỏ giọng)']


def keep_pdf_sketch(client, url, project, provider, scene, color):
    png = BytesIO()
    Image.new("RGB", (768, 432), color).save(png, "PNG")
    provider.data = png.getvalue()
    image_id = str(uuid4())
    sketches = url + "/screenplay-sketches"
    result = sketch_events(client.post(sketches + "/stream", json={
        "request_id": image_id, "scene_id": scene["id"], "revision": project["revision"],
    }))[-1]
    assert result["type"] == "result", result
    kept = client.post(f"{sketches}/{image_id}/keep", json={"revision": result["project"]["revision"]})
    assert kept.status_code == 200, kept.text
    return kept.json(), kept.json()["screenplay_sketches"][-1]


def pdf_colors(pages):
    return sorted(image.image.getpixel((0, 0)) for page in pages for image in page.images)


def test_pdf_uses_frozen_sketch_and_falls_back_per_scene(screenplay_sketch_request, tmp_path):
    client, url, project, _, provider = screenplay_sketch_request
    first, second = project["screenplay"]["scenes"]
    legacy = select(client, project)[0].json()
    legacy_path = f"{url}/screenplay-selections/{legacy['screenplay_handoff']['id']}/pdf"
    project, image_a = keep_pdf_sketch(client, url, legacy, provider, first, "red")
    project, _ = keep_pdf_sketch(client, url, project, provider, second, "green")
    project = select(client, project)[0].json()
    choice = project["screenplay_handoff"]
    path = f"{url}/screenplay-selections/{choice['id']}/pdf"
    with_images = path + "?include_images=true"
    project, _ = keep_pdf_sketch(client, url, project, provider, first, "blue")

    result = client.get(with_images)
    assert result.status_code == 200, result.text
    assert pdf_colors(PdfReader(BytesIO(result.content)).pages) == [(0, 128, 0), (255, 0, 0)]
    assert result.headers["content-disposition"].endswith(f"{choice['id']}-kem-anh.pdf" + '"')
    assert result.headers["cache-control"] == "no-store"
    assert client.get(with_images, headers=bearer("bob")).status_code == 404
    plain = client.get(path)
    assert not pdf_colors(PdfReader(BytesIO(plain.content)).pages)
    legacy_plain = client.get(legacy_path)
    legacy_illustrated = client.get(legacy_path + "?include_images=true")
    assert legacy_illustrated.content == legacy_plain.content
    assert legacy_illustrated.headers["content-disposition"] == legacy_plain.headers["content-disposition"]

    edited = edit(project)
    edited["screenplay"]["scenes"][0]["blocks"][0]["text"] = "Bản đang sửa."
    project = client.put(url, json=edited).json()
    assert client.get(with_images).content == result.content
    calls = len(provider.requests)
    file = scene_sketches.get_image_store().path(project["id"], image_a["asset_id"])
    original = file.read_bytes()
    missing = "Ảnh minh họa đã chọn không còn khả dụng."

    def check_missing():
        response = client.get(with_images)
        assert response.status_code == 200, response.text
        pages = PdfReader(BytesIO(response.content)).pages
        text = "\n".join(p.extract_text() for p in pages)
        assert pdf_colors(pages) == [(0, 128, 0)]
        assert text.count(missing) == 1
        assert text.index(first["heading"]) < text.index(missing) < text.index(first["blocks"][0]["text"])
        assert second["blocks"][0]["text"] in text
        assert client.get(url).json() == project

    file.unlink()
    check_missing()
    file.write_bytes(b"corrupt PNG")
    check_missing()
    file.write_bytes(original)
    project = client.post(f"{url}/screenplay-sketches/{image_a['id']}/discard",
                          json={"revision": project["revision"]}).json()
    assert file.is_file() and project["screenplay_handoff"] == choice
    check_missing()
    assert client.get(path).content == plain.content
    assert len(provider.requests) == calls
    (tmp_path / "missing-illustration.pdf").write_bytes(client.get(with_images).content)


@pytest.mark.parametrize("oversized", [False, True])
def test_illustrated_pdf_paginates_long_dialogue(screenplay_sketch_request, oversized, tmp_path):
    client, url, project, _, provider = screenplay_sketch_request
    body = edit(project)
    first, second = body["screenplay"]["scenes"]
    target = first if oversized else second
    heading = "NỘI. NHÀ — ĐÊM"
    target["heading"] = ("Tiêu đề dài\n" * 33 if oversized else "") + heading
    markers = [f"CÂU{i:03}" for i in range(130)]
    target["blocks"].insert(0, dict(block("dialogue", "\n".join(markers)), speaker="Mẹ\n(nhỏ giọng)"))
    if not oversized:
        first["blocks"] = [block(text="\n".join(["Cảnh trước."] * 19))]
    saved = client.put(url, json=body)
    assert saved.status_code == 200, saved.text
    project, _ = keep_pdf_sketch(client, url, saved.json(), provider, target, "yellow")
    project = select(client, project)[0].json()
    response = client.get(f"{url}/screenplay-selections/{project['screenplay_handoff']['id']}/pdf?include_images=true")
    assert response.status_code == 200, response.text
    pages = PdfReader(BytesIO(response.content)).pages
    texts = [p.extract_text() for p in pages]
    assert pdf_colors(pages) == [(255, 255, 0)]
    assert len(pages[1].images) == 1 and markers[0] in texts[1]
    assert heading in texts[0 if oversized else 1]
    assert heading not in texts[1 if oversized else 0]
    assert findall(r"CÂU\d{3}", "\n".join(texts)) == markers
    assert all("Mẹ" in text and "(nhỏ giọng)" in text for text in texts if "CÂU" in text)
    (tmp_path / "illustrated-dialogue.pdf").write_bytes(response.content)
