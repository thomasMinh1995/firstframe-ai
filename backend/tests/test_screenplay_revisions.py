from copy import deepcopy
from uuid import uuid4
import json
import pytest
from test_screenplay_writing import writing, generate, adopt
from test_screenplays import edit, block
from test_projects import payload, project_client
from test_draft_runs import drafting
from app.api.routes import screenplays
from app.api.schemas.screenplays import BlockRevisionResult
from app.application.ai_provider import StructuredResult


def setup_blocks(writing,monkeypatch):
    client,provider,p,text=writing
    body=edit(p);body['screenplay']['scenes'][0]['blocks']=[block(text='Giữ đoạn này.'),block('dialogue','Con chưa quyết định.'),block(text='Giữ kết mở.')]
    p=client.put(f"/api/projects/{p['id']}",json=body).json()
    def revise(request):
        provider.requests.append(request)
        data=json.loads(request.input_text)
        return StructuredResult(output=BlockRevisionResult(replacements=[{'block_id':b['id'],'expected':{k:b[k] for k in ('kind','text','speaker')},'replacement':{'kind':b['kind'],'text':'  Con im lặng.  ','speaker':b['speaker']}} for b in data['selected_blocks']]),model='revision-fixture')
    monkeypatch.setattr(provider,'request_structured',revise)
    return client,provider,p


def test_scoped_blocks_preview_apply_repeat_and_guarded_undo(writing,monkeypatch):
    client,provider,p=setup_blocks(writing,monkeypatch);url=f"/api/projects/{p['id']}"
    target=p['screenplay']['scenes'][0];selected=target['blocks'][1]['id']
    result=client.post(url+'/screenplay-proposals',json={'revision':p['revision'],'request_id':str(uuid4()),'target_scene_id':target['id'],'instructions':'Giảm thoại cảnh 1','scope':'blocks','block_ids':[selected]})
    assert result.status_code==200,result.text
    ready=result.json();proposal=ready['screenplay_proposals'][-1];after=proposal['scene']
    assert after['heading']==target['heading']
    assert after['blocks'][0]==target['blocks'][0] and after['blocks'][2]==target['blocks'][2]
    assert [b['id'] for b in after['blocks']]==[b['id'] for b in target['blocks']]
    forged=deepcopy(after);forged['blocks'][0]['text']='Ngoài phạm vi'
    assert client.put(url,json={**payload(ready),'screenplay_proposal_previews':{proposal['id']:forged}}).status_code==422
    applied=client.post(url+f"/screenplay-proposals/{proposal['id']}/apply",json={'revision':ready['revision']})
    assert applied.status_code==200,applied.text
    saved=applied.json();assert saved['screenplay']['scenes'][0]==after
    assert saved['screenplay']['scenes'][1]==p['screenplay']['scenes'][1]
    assert client.post(url+f"/screenplay-proposals/{proposal['id']}/apply",json={'revision':ready['revision']}).json()==saved
    undone=client.post(url+f"/screenplay-proposals/{proposal['id']}/undo",json={'revision':saved['revision']})
    assert undone.status_code==200,undone.text
    assert undone.json()['screenplay']['scenes']==p['screenplay']['scenes']
    assert client.post(url+f"/screenplay-proposals/{proposal['id']}/undo",json={'revision':saved['revision']}).json()==undone.json()
    assert len(provider.requests)==1


def test_undo_refuses_target_edited_after_apply(writing):
    client,provider,p,_=writing;url=f"/api/projects/{p['id']}"
    ready=generate(client,p)[0].json();proposal=ready['screenplay_proposals'][-1]
    p=client.post(url+f"/screenplay-proposals/{proposal['id']}/apply",json={'revision':ready['revision']}).json()
    body=edit(p);body['screenplay']['scenes'][0]['blocks'][0]['text']='Chữ mới của tác giả'
    p=client.put(url,json=body).json()
    assert client.post(url+f"/screenplay-proposals/{proposal['id']}/undo",json={'revision':p['revision']}).status_code==409
    assert client.get(url).json()==p


@pytest.mark.parametrize("outcome", ["action_selected", "speaker_changed", "kind_changed", "apply", "discard", "stale"])
def test_dialogue_only_revision_lifecycle(writing, monkeypatch, outcome):
    client, provider, project = setup_blocks(writing, monkeypatch)
    url = f"/api/projects/{project['id']}"
    scene = project["screenplay"]["scenes"][0]
    index = 0 if outcome == "action_selected" else 1
    request = {"revision": project["revision"], "request_id": str(uuid4()),
               "target_scene_id": scene["id"], "scope": "blocks", "dialogue_only": True,
               "block_ids": [scene["blocks"][index]["id"]]}
    generate_revision = provider.request_structured
    if outcome in ("speaker_changed", "kind_changed"):
        def altered(request):
            result = generate_revision(request)
            replacement = result.output.replacements[0].replacement
            replacement.speaker = "Cha" if outcome == "speaker_changed" else ""
            if outcome == "kind_changed":
                replacement.kind = "action"
            return result
        monkeypatch.setattr(provider, "request_structured", altered)
    response = client.post(url + "/screenplay-proposals", json=request)
    if index == 0:
        assert response.status_code == 422 and "khối thoại" in response.json()["detail"]
        assert response.json()["code"] == "revision_dialogue"
        assert not provider.requests
        return
    if outcome in ("speaker_changed", "kind_changed"):
        assert response.status_code == 502
        assert client.get(url).json()["screenplay"] == project["screenplay"]
        return

    assert response.status_code == 200, response.text
    ready = response.json()
    proposal = ready["screenplay_proposals"][-1]
    assert proposal["dialogue_only"] is True
    assert ready["screenplay"] == project["screenplay"]
    assert proposal["scene"]["blocks"][::2] == scene["blocks"][::2]
    route = url + f"/screenplay-proposals/{proposal['id']}"
    replay = {**request, "dialogue_only": False}
    assert client.post(url + "/screenplay-proposals", json=replay).status_code == 409
    forged = deepcopy(proposal["scene"])
    forged["blocks"][1]["speaker"] = "Cha"
    assert client.post(route + "/apply", json={"revision": ready["revision"], "scene": forged}).status_code == 422
    if outcome == "discard":
        saved = client.post(route + "/discard", json={"revision": ready["revision"]}).json()
        assert saved["screenplay"] == project["screenplay"]
        assert client.post(route + "/apply", json={"revision": saved["revision"]}).status_code == 409
    elif outcome == "stale":
        changed = edit(ready)
        changed["screenplay"]["scenes"][0]["blocks"][1]["text"] = "Chữ mới của tác giả."
        saved = client.put(url, json=changed).json()
        assert client.post(route + "/apply", json={"revision": saved["revision"]}).status_code == 409
        assert client.get(url).json()["screenplay"] == saved["screenplay"]
    else:
        preview = deepcopy(proposal["scene"])
        preview["blocks"][1]["text"] = "  Con sẽ nghĩ thêm.  "
        saved = client.post(route + "/apply", json={"revision": ready["revision"], "scene": preview}).json()
        assert saved["screenplay"]["scenes"][0] == preview
        restored = client.post(route + "/undo", json={"revision": saved["revision"]}).json()
        assert restored["screenplay"]["scenes"] == project["screenplay"]["scenes"]
    assert len(provider.requests) == 1


@pytest.mark.parametrize('foreign_replacement', [False, True])
def test_block_script_guard_preserves_foreign_author_text_outside_scope(writing, monkeypatch, foreign_replacement):
    client, provider, p = setup_blocks(writing, monkeypatch)
    url = f"/api/projects/{p['id']}"
    body = edit(p)
    body['screenplay']['scenes'][0]['blocks'][0]['text'] = 'Tác giả giữ nguyên chữ 原文.'
    p = client.put(url, json=body).json()
    target = p['screenplay']['scenes'][0]
    selected = target['blocks'][1]
    def output(request):
        provider.requests.append(request)
        return StructuredResult(output=BlockRevisionResult(replacements=[{
            'block_id':selected['id'], 'expected':{k:selected[k] for k in ('kind','text','speaker')},
            'replacement':{'kind':'dialogue','speaker':selected['speaker'],
                           'text':'Con vẫn chưa quyết định.' + (' 漉漉的' if foreign_replacement else '')}}]),model='fixture')
    monkeypatch.setattr(provider, 'request_structured', output)
    response = client.post(url+'/screenplay-proposals', json={'revision':p['revision'],
        'request_id':str(uuid4()),'target_scene_id':target['id'],'scope':'blocks','block_ids':[selected['id']]})
    assert response.status_code == (502 if foreign_replacement else 200)
    saved = client.get(url).json()
    assert saved['screenplay'] == p['screenplay']
    assert len(provider.requests) == 1


def test_resolver_and_direct_api_do_not_rewrite_wrong_scene_or_structure(writing):
    client,provider,p,_=writing;url=f"/api/projects/{p['id']}";scene=p['screenplay']['scenes'][0]
    body={'revision':p['revision'],'request_id':str(uuid4()),'target_scene_id':scene['id'],'instructions':'Giảm thoại cảnh 2'}
    resolved=client.post(url+'/screenplay-revision-target',json=body).json()
    assert resolved['scene_id']==p['screenplay']['scenes'][1]['id']
    assert client.post(url+'/screenplay-proposals',json=body).status_code==422
    body['instructions']='Thêm cảnh ở cuối rồi đổi kết thúc'
    result=client.post(url+'/screenplay-revision-target',json=body).json()
    assert result['kind']=='candidate' and len(result['affected_scene_ids'])==2
    assert client.post(url+'/screenplay-proposals',json=body).status_code==422
    assert provider.requests==[]


def test_forged_expected_block_does_not_create_ready_proposal(writing,monkeypatch):
    client,provider,p=setup_blocks(writing,monkeypatch);url=f"/api/projects/{p['id']}";target=p['screenplay']['scenes'][0]
    original=provider.request_structured
    def wrong(request):
        result=original(request);result.output.replacements[0].expected.text='Không phải nguồn'
        return result
    monkeypatch.setattr(provider,'request_structured',wrong)
    response=client.post(url+'/screenplay-proposals',json={'revision':p['revision'],'request_id':str(uuid4()),'target_scene_id':target['id'],'scope':'blocks','block_ids':[target['blocks'][1]['id']]})
    assert response.status_code==502,response.text
    assert client.get(url).json()['screenplay']==p['screenplay']


def test_verified_feedback_can_request_block_revision_without_new_prompt(writing,monkeypatch):
    from test_screenplay_review import ReviewProvider
    from app.api.routes import screenplay_reviews
    client,provider,p=setup_blocks(writing,monkeypatch);url=f"/api/projects/{p['id']}";target=p['screenplay']['scenes'][0]
    monkeypatch.setattr(screenplay_reviews,'get_review_provider',lambda:ReviewProvider())
    result=client.post(url+'/screenplay-reviews',json={'revision':p['revision'],'request_id':str(uuid4()),'target_scene_id':target['id']})
    assert result.status_code==200,result.text
    p=result.json();review=p['screenplay_reviews'][-1];note=review['notes'][0]
    body={'revision':p['revision'],'request_id':str(uuid4()),'target_scene_id':target['id'],'scope':'blocks','block_ids':[target['blocks'][0]['id']],'review_id':review['id'],'note_id':note['id']}
    bad=client.post(url+'/screenplay-proposals',json={**body,'note_id':str(uuid4())})
    assert bad.status_code==409 and not provider.requests
    response=client.post(url+'/screenplay-proposals',json=body)
    assert response.status_code==200,response.text
    proposal=response.json()['screenplay_proposals'][-1]
    assert proposal['review_id']==review['id'] and proposal['note_id']==note['id']
    assert note['observation'] in json.loads(provider.requests[-1].input_text)['author_request']
    assert client.post(url+'/screenplay-proposals',json=body).json()==response.json()
    assert len(provider.requests)==1


def test_structural_candidate_keeps_original_and_records_impact(drafting):
    from test_draft_runs import begin,complete
    client,providers,p,base,url,body=begin(drafting)
    r,c=complete(client,url)
    p=client.post(url+'/adopt',json={'revision':p['revision'],'candidate_revision':c['revision']}).json()
    request={'revision':p['revision'],'request_id':str(uuid4()),'revision_instructions':'Thêm cảnh ở cuối, giữ kết mở.'}
    response=client.post(base,json=request);assert response.status_code==200,response.text
    next_url=base+'/'+request['request_id']
    r,c=complete(client,next_url)
    assert r['revision_instructions']==request['revision_instructions']
    assert r['affected_scene_ids']==[s['id'] for s in p['screenplay']['scenes']]
    assert client.get(f"/api/projects/{p['id']}").json()==p
    assert client.post(base,json={**request,'revision_instructions':'Một yêu cầu khác'}).status_code==409
    adopted=client.post(next_url+'/adopt',json={'revision':p['revision'],'candidate_revision':c['revision']})
    assert adopted.status_code==200,adopted.text
    assert adopted.json()['constraints'][-1]==request['revision_instructions']


def test_block_revision_keeps_unfinished_fields_outside_scope(writing,monkeypatch):
    client,provider,p=setup_blocks(writing,monkeypatch);url=f"/api/projects/{p['id']}"
    data=edit(p);data['screenplay']['scenes'][0]['heading']='';data['screenplay']['scenes'][0]['blocks'][0]['text']=''
    p=client.put(url,json=data).json();scene=p['screenplay']['scenes'][0]
    result=client.post(url+'/screenplay-proposals',json={'revision':p['revision'],'request_id':str(uuid4()),'target_scene_id':scene['id'],'scope':'blocks','block_ids':[scene['blocks'][1]['id']]})
    assert result.status_code==200,result.text
    revised=result.json()['screenplay_proposals'][-1]['scene']
    assert revised['heading']=='' and revised['blocks'][0]['text']==''


def test_undo_preserves_other_scene_edits(writing):
    client,provider,p,_=writing;url=f"/api/projects/{p['id']}"
    ready=generate(client,p)[0].json();proposal=ready['screenplay_proposals'][-1]
    p=client.post(url+f"/screenplay-proposals/{proposal['id']}/apply",json={'revision':ready['revision']}).json()
    data=edit(p);data['screenplay']['scenes'][1]['blocks']=[block(text='Phần khác được giữ nguyên.')]
    p=client.put(url,json=data).json()
    undone=client.post(url+f"/screenplay-proposals/{proposal['id']}/undo",json={'revision':p['revision']})
    assert undone.status_code==200,undone.text
    assert undone.json()['screenplay']['scenes'][1]==p['screenplay']['scenes'][1]


def test_undo_refuses_reused_original_block_ids(writing):
    client,provider,p,_=writing;url=f"/api/projects/{p['id']}"
    original=block(text='Khối gốc trước khi nhận.')
    data=edit(p);data['screenplay']['scenes'][0]['blocks']=[original]
    p=client.put(url,json=data).json()
    ready=generate(client,p)[0].json();proposal=ready['screenplay_proposals'][-1]
    p=client.post(url+f"/screenplay-proposals/{proposal['id']}/apply",json={'revision':ready['revision']}).json()
    data=edit(p);data['screenplay']['scenes'][1]['blocks']=[original]
    changed=client.put(url,json=data);assert changed.status_code==200,changed.text
    p=changed.json()
    result=client.post(url+f"/screenplay-proposals/{proposal['id']}/undo",json={'revision':p['revision']})
    assert result.status_code==409,result.text
    assert client.get(url).json()==p


def test_apply_rejects_preview_colliding_with_neighbor_without_writing(writing):
    client,provider,p,_=writing;url=f"/api/projects/{p['id']}"
    data=edit(p);data['screenplay']['scenes'][1]['blocks']=[block(text='Cảnh bên cạnh.')]
    p=client.put(url,json=data).json()
    ready=generate(client,p)[0].json();proposal=ready['screenplay_proposals'][-1]
    preview=deepcopy(proposal['scene'])
    preview['blocks'][0]['id']=ready['screenplay']['scenes'][1]['blocks'][0]['id']
    result=client.post(url+f"/screenplay-proposals/{proposal['id']}/apply",json={'revision':ready['revision'],'scene':preview})
    assert result.status_code==422,result.text
    assert client.get(url).json()==ready


@pytest.mark.parametrize("instructions,expected", [
    ("Thêm cánh hoa rơi xuống bàn", "a"),
    ("THEM   CANH HOA roi xuong ban", "a"),
    ("Thêm cánh cửa hé mở, bỏ cánh chim", "a"),
    ("Thêm cảnh hoa rơi xuống bàn", "structure"),
    ("Thêm cánh hoa trong cảnh 2", "b"),
    ("Thêm cạnh 2 chiếc ly một lá thư", "a"),
    ("Bỏ cánh tay khỏi khung hình", "a"),
    ("Đổi kết quả cuộc thi", "a"),
    ("Rút gọn câu thoại, không thay kết thúc", "a"),
    ("Rut gon cau thoai, dung thay doi ket thuc", "a"),
    ("Không cần thêm cảnh mới. Chỉ sửa lời thoại.", "a"),
    ("Đừng xóa cảnh 2, sửa thoại cảnh 1", "a"),
    ("Không đổi kết thúc nhưng thêm cảnh sau cảnh 2", "structure"),
    ("Rút gọn thoại, không sửa cảnh 1", "select"),
    ("Chỉ sửa cảnh 2, không động vào cảnh 1", "b"),
    ("Không thay kết thúc của cảnh 2, chỉ sửa cảnh 1", "a"),
    ("Sửa cảnh 1, không phải cảnh 2", "a"),
    ("Không chỉ thêm cảnh mà còn rút gọn thoại", "structure"),
    ("Sắp xếp lại các câu thoại", "a"),
    ("Đổi thứ tự hai khối thoại", "a"),
    ("Không đổi kết, chỉ thêm cánh hoa", "a"),
    ("Xóa một cảnh, không đổi kết thúc", "structure"),
    ("Thêm một cảnh trước cảnh thứ hai", "structure"),
    ("Sửa cảnh thứ hai", "b"),
    ("Sửa cảnh 2A", "select"),
    ("Sửa cảnh thứ mười hai", "select"),
    ("Sửa cảnh cười ở bàn ăn", "a"),
    ("Sửa cảnh cưới ở sân đình", "a"),
    ("Giảm thoại cảnh 1, đừng sửa cảnh cuối", "a"),
    ("Không sửa cảnh đầu", "select"),
    ("Sửa cảnh đầu và cảnh cuối", "structure"),
    ("Tạo cảnh mới sau cảnh 2", "structure"),
    ("Bổ sung một cảnh mở đầu", "structure"),
    ("Đổi cấu trúc kịch bản", "structure"),
    ("Viết lại kết thúc", "structure"),
    ("Rút gọn thoại nhưng không sửa kết thúc", "a"),
    ("Thêm câu thoại vào cảnh 2", "b"),
    ("Thay kết nối giữa hai câu thoại", "a"),
    ("Change the order of the scenes", "structure"),
    ("Shorten the dialogue without changing the ending", "a"),
    ("Chỉ sửa cảnh 2, đừng thay đổi cảnh 1", "b"),
    ("Sửa cảnh -1", "out_of_range"),
    ("Sửa cảnh 1 hoặc cảnh 2", "multiple"),
    ("Tách cảnh 1 thành hai cảnh", "structure"),
    ("Viết lại toàn bộ kịch bản", "structure"),
    ("Viết lại cảnh này", "a"),
    ("Không thay đổi kết thúc, thêm một cánh hoa.", "a"),
    ("Do not delete scene 2. Edit scene 1.", "a"),
    ("Giảm thoại, không thay đổi thứ tự cảnh", "a"),
    ("Thêm cảnh sau cảnh 2", "structure"),
    ("them mot canh moi", "structure"),
    ("Bỏ cảnh 2", "structure"),
    ("Đổi kết", "structure"),
    ("Thay đổi kết thúc", "structure"),
    ("Sắp xếp lại các cảnh", "structure"),
    ("Sửa cả hai cảnh", "structure"),
    ("Sửa cảnh 1 và cảnh 2", "structure"),
    ("Sua canh 1 den 2", "structure"),
    ("Sửa cảnh 1–2", "structure"),
    ("Sửa cảnh 1 hoặc 2", "multiple"),
    ("Sửa cảnh 1 như cảnh 2", "multiple"),
    ("Giảm thoại cảnh khác", "select"),
    ("Sửa cảnh đó", "select"),
    ("Cảnh số 99", "out_of_range"),
    ("Cảnh 0", "out_of_range"),
    ("Cảnh 01, giữ khung hình cảnh 1", "a"),
    ("Sửa cảnh thứ 2", "b"),
    ("Sửa cảnh cuối", "b"),
    ("Giảm thoại CẢNH 2", "b"),
    ("Don't change the ending, shorten the dialogue.", "a"),
    ("Add a scene after scene 2", "structure"),
    ("Edit scenes 1 and 2", "structure"),
    ("Scene 1 or scene 2", "multiple"),
    ("Fix the scenery, keep the preorder receipt", "a"),
    ("", "a"),
])
def test_revision_target_scope(instructions, expected):
    from types import SimpleNamespace
    from unicodedata import normalize

    from app.application.screenplay_revisions import resolve_target

    scenes = [SimpleNamespace(id=key) for key in ("a", "b")]
    project = SimpleNamespace(screenplay=SimpleNamespace(scenes=scenes))
    result = resolve_target(project, normalize("NFD", instructions), "a")
    if expected in ("a", "b"):
        assert result["kind"] == "scene" and result["scene_id"] == expected
        assert result["affected_scene_ids"] == [expected]
    else:
        assert result["kind"] == ("candidate" if expected == "structure" else "clarify")
        assert result["scene_id"] is None and result["code"] == expected
        assert result["affected_scene_ids"] == (["a", "b"] if expected == "structure" else [])


def test_revision_target_requires_confirmation_before_writer(writing):
    client, provider, project, _ = writing
    route = f"/api/projects/{project['id']}/screenplay-"
    first, second = project["screenplay"]["scenes"]
    for instructions, kind in [
        ("Sửa cảnh số 2", "scene"), ("Thêm cảnh sau cảnh 2", "candidate"),
        ("Sửa cảnh 1 và 2", "candidate"), ("Sửa cảnh 1 hoặc 2", "clarify"),
        ("Sửa cảnh khác", "clarify"), ("Sửa cảnh 99", "clarify"),
    ]:
        body = dict(revision=project["revision"], request_id=str(uuid4()),
                    target_scene_id=first["id"], instructions=instructions)
        preview = client.post(route + "revision-target", json=body).json()
        assert preview["kind"] == kind
        if kind == "scene":
            assert preview["scene_id"] == second["id"]
        response = client.post(route + "proposals", json=body)
        assert response.status_code == 422 and response.json()["code"] == "revision_target"
        stream = client.post(route + "proposals/stream", json=body)
        event = json.loads(stream.text.splitlines()[-1])
        assert event["type"] == "error" and event["code"] == "revision_target"
        params = {"stream_version": 2, "request_id": body["request_id"]}
        v2 = client.post(route + "proposals/stream", params=params, json=body)
        assert v2.status_code == 422 and v2.json()["code"] == "revision_target"
    stale = {**body, "target_scene_id": str(uuid4()), "instructions": "Sửa cảnh 1"}
    assert client.post(route + "revision-target", json=stale).json()["kind"] == "clarify"
    assert client.post(route + "proposals", json=stale).status_code == 422
    assert not provider.requests
    assert client.get(f"/api/projects/{project['id']}").json() == project


def test_revision_target_confirmed_scene_keeps_original_instruction(writing):
    client, provider, project, _ = writing
    route = f"/api/projects/{project['id']}/screenplay-"
    first, second = project["screenplay"]["scenes"]
    body = dict(revision=project["revision"], request_id=str(uuid4()), target_scene_id=first["id"],
                instructions="Thêm cánh hoa rơi xuống bàn ở cảnh 2")
    target = client.post(route + "revision-target", json=body).json()
    assert target["scene_id"] == second["id"] and not provider.requests
    response = client.post(route + "proposals", json={**body, "target_scene_id": target["scene_id"]})
    assert response.status_code == 200, response.text
    proposal = response.json()["screenplay_proposals"][-1]
    assert proposal["target_scene_id"] == second["id"]
    assert proposal["instructions"] == body["instructions"]
    assert body["instructions"] in provider.requests[0].input_text
    assert response.json()["screenplay"] == project["screenplay"] and len(provider.requests) == 1


def test_revision_target_negation_keeps_dialogue_scope(writing, monkeypatch):
    client, provider, project = setup_blocks(writing, monkeypatch)
    scene = project["screenplay"]["scenes"][0]
    line = scene["blocks"][1]
    body = dict(revision=project["revision"], request_id=str(uuid4()), target_scene_id=scene["id"],
                scope="blocks", dialogue_only=True, block_ids=[line["id"]],
                instructions="Rút gọn câu thoại, không thay kết thúc")
    response = client.post(f"/api/projects/{project['id']}/screenplay-proposals/stream", json=body)
    event = json.loads(response.text.splitlines()[-1])
    assert event["type"] == "result", event
    proposal = event["project"]["screenplay_proposals"][-1]
    assert proposal["scene"]["blocks"][::2] == scene["blocks"][::2]
    assert proposal["scene"]["blocks"][1]["speaker"] == line["speaker"]
    assert proposal["dialogue_only"] and len(provider.requests) == 1
