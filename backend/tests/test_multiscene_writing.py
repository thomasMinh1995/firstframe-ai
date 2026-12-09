import json
from copy import deepcopy
from pathlib import Path
from uuid import uuid4

import pytest

from app.api.schemas.projects import ScreenplayProposal, PendingQuestion
from app.api.schemas.screenplays import SceneWritingResult, ScriptBlock
from app.application.screenplay_composition import (
    can_compose, composition_request, fixed_beats, per_scene_dialogue, speaker_voices, speaker_addresses,
    reaction_options, render_composition, SceneComposition, SceneSourceConflict,
)
from app.application.ai_provider import ProviderMetadata, StructuredResult, MalformedProviderResponseError
from app.application.screenplay_writing import write_scene
from scripts.check_multiscene_writing import prepare, contracts
from test_screenplay_composition import CompositionProvider, Unchecked

CASES = json.loads((Path(__file__).resolve().parents[2]/'docs/evaluations/qa01-new-briefs-qwen7b-2026-10-30/cases.json').read_text())


def proposal(case, index=0):
    script=prepare(case)
    return ScreenplayProposal(id=str(uuid4()),created_at='QA',source_revision=1,source_content='synthetic QA',
        source_screenplay=script,source_outline=script.source_outline.model_copy(deep=True),
        target_scene_id=script.scenes[index].id,prompt_version='QA')


@pytest.mark.parametrize('case',CASES,ids=lambda c:c['id'])
def test_author_per_scene_dialogue_uses_source_constraints_not_empty_request(case):
    p=proposal(case); before=p.model_dump(mode='json')
    assert per_scene_dialogue(p)==case['required_speakers']
    assert can_compose(p)
    request,_=composition_request(p,'English' if case['language']=='en' else 'Vietnamese')
    field=request.response_model.model_fields['dialogue'].annotation
    if case['required_speakers']:
        fields=field.model_json_schema()['properties']
        assert list(fields)==['line_1','line_2']
        for name,speaker in zip(fields,case['required_speakers']):
            model=field.model_fields[name].annotation
            schema=model.model_json_schema()['properties']
            assert schema['speaker']['const']==speaker and 'intent' in schema and 'text' not in schema
    assert p.model_dump(mode='json')==before


@pytest.mark.parametrize('text',[
    'Mỗi cảnh không cần hai câu thoại, mẹ nói một câu, con gái đáp một câu.',
    'Mỗi cảnh có hai câu thoại, đều do mẹ nói.',
    'Mẹ nói một câu, con gái đáp một câu.',
    'Each scene has two short dialogue lines, both from Mother.',
    'Mỗi cảnh có thể có hai câu thoại, mẹ nói một câu, con gái đáp một câu.',
    'Mỗi cảnh có hai câu thoại; không cho mẹ nói một câu, con gái đáp một câu.',
])
def test_dialogue_binding_does_not_guess_order_or_scope(text):
    case=deepcopy(CASES[0]);case['constraints']=[text]
    assert per_scene_dialogue(proposal(case))==[]


def test_conflicting_order_is_not_silently_chosen():
    case=deepcopy(CASES[0])
    case['constraints'].append('Mỗi cảnh có hai câu thoại: con gái nói một câu, mẹ đáp một câu.')
    assert per_scene_dialogue(proposal(case))==[]
    assert not can_compose(proposal(case))


@pytest.mark.parametrize('text',[
    'Mỗi cảnh có ba câu thoại, mẹ nói trước rồi con gái trả lời.',
    'Mẹ nói một câu, con gái đáp một câu.',
])
def test_unsupported_dialogue_request_is_not_silently_replaced_with_silence(text):
    case=deepcopy(CASES[0]);case['constraints']=[text]
    assert not can_compose(proposal(case))


def test_model_plan_and_pending_questions_are_not_author_dialogue_requests():
    p=proposal(CASES[0]); source=p.source_screenplay.source_outline.source
    request=source.context.constraints[1];source.context.constraints=[]
    source.draft.sections[0].content=request
    source.context.pending_questions=[PendingQuestion(question=request,input_index=0)]
    assert per_scene_dialogue(p)==[]


def test_completed_dialogue_does_not_block_next_reconciled_author_beat():
    case=deepcopy(CASES[0]);case['origin']='ai_proposal'
    p=proposal(case);first=p.source_screenplay.scenes[0]
    first.blocks=[ScriptBlock(id=str(uuid4()),kind='action',text=case['scenes'][0]['action']),
                  ScriptBlock(id=str(uuid4()),kind='dialogue',text='Con cần thêm thời gian.',speaker='Con gái')]
    p.target_scene_id=p.source_screenplay.scenes[1].id
    beats,reconciled=fixed_beats(p)
    assert reconciled and beats==[case['scenes'][1]['action']]
    request,_=composition_request(p,'Vietnamese');data=json.loads(request.input_text)
    assert data['previous_scenes'][0]['blocks'][1]['text']=='Con cần thêm thời gian.'
    assert data['fixed_action_beats']==beats
    assert data['target_scene']['characters']==['Mẹ','Con gái']
    first.blocks[0].text='Mẹ cất vé vào ngăn kéo.'
    assert not fixed_beats(p)[1]


@pytest.mark.parametrize("silence", [False, True])
def test_later_scene_keeps_authored_action_order_actors_and_prop_state(silence):
    prior_action = "Lan đặt hộp còn niêm phong lên bàn."
    target_actions = [
        "Mai đẩy hộp về phía Lan.",
        "Lan đặt ngón tay lên mép giấy niêm phong. Hộp vẫn đóng.",
    ]
    p = proposal({
        "title": "Chiếc hộp", "idea": 'Lan nghe Mai bảo “chờ một lát” trước khi đặt hộp.',
        "constraints": ["Không lời thoại."] if silence else ["Lan xưng mình gọi cậu."],
        "origin": "author_input", "language": "vi", "scenes": [
            {"title": "Đặt hộp", "action": prior_action, "characters": "Lan, Mai"},
            {"title": "Giấy niêm phong", "action": "\n".join(target_actions), "characters": "Lan, Mai"},
        ],
    }, index=1)
    script = p.source_screenplay
    script.scenes[0].blocks = [ScriptBlock(id=str(uuid4()), kind="action", text=prior_action)]
    before = p.model_dump()

    class Provider:
        metadata = ProviderMetadata("fake", "writer", {})
        requests = []

        def request_structured(self, request):
            self.requests.append(json.loads(request.input_text))
            if "fixed_action_beats" in self.requests[-1]:
                assert self.requests[-1]["already_completed_actions"] == [prior_action]
                data = {"heading": script.scenes[1].heading, "translations": [], "dialogue": []}
                if silence:
                    assert request.response_model.model_json_schema()["properties"]["dialogue"]["maxItems"] == 0
                else:
                    data["dialogue"] = [{"speaker": "Lan", "after_action": 1, "text": "Để mình nghĩ đã."}]
                return StructuredResult(output=request.response_model.model_validate(data), model="writer")
            return StructuredResult(output=SceneWritingResult(scene={
                "heading": script.scenes[1].heading, "blocks": [
                    {"kind": "action", "text": prior_action},
                    {"kind": "action", "text": "Mai mở hộp."},
                ],
            }), model="writer")

    provider = Provider()
    result = write_scene(p, provider)
    assert result.status == "ready"
    assert (result.scene.id, result.scene.source_scene_id) == (script.scenes[1].id, script.scenes[1].source_scene_id)
    assert [block.text for block in result.scene.blocks if block.kind == "action"] == [
        "Mai đẩy hộp về phía Lan.", "Lan đặt ngón tay lên mép giấy niêm phong.", "Hộp vẫn đóng.",
    ]
    assert [block.kind for block in result.scene.blocks] == (
        ["action", "action", "action"] if silence else ["action", "dialogue", "action", "action"]
    )
    assert len(provider.requests) == 1 and p.model_dump() == before
    if not silence:
        assert result.scene.blocks[1].speaker == "Lan"
        assert provider.requests[0]["speaker_self_references"] == {"Lan": "mình"}
        assert provider.requests[0]["speaker_addresses"] == {"Lan": "cậu"}


def test_scene_refinement_uses_full_writer_instead_of_ignoring_new_request():
    p=proposal(CASES[0]);p.instructions='Chỉ viết một câu của mẹ ở cảnh này.'
    assert not can_compose(p)


@pytest.mark.parametrize(("speaker", "unusable"), [
    ("Hạnh", "Chị nghe tiếng máy rè!"),
    ("Nam", "Hạnh ơi, chị nghe tiếng máy rè!"),
    ("Nam", "Em trai Nam lấy tua vít rồi ngồi xuống cạnh bàn."),
    ("Hạnh", "Tôi chưa biết."),
])
def test_optional_vietnamese_dialogue_retains_only_usable_reactions(speaker, unusable):
    case = deepcopy(CASES[1])
    case["constraints"] = ["Hạnh xưng chị gọi em.", "Nam xưng em gọi chị."]
    p = proposal(case, index=1)
    script = p.source_screenplay
    script.scenes[0].blocks = [
        ScriptBlock(id=str(uuid4()), kind="action", text=case["scenes"][0]["action"]),
        ScriptBlock(id=str(uuid4()), kind="dialogue", speaker="HẠNH", text="Hạnh: “Nam ơi, chị nghe tiếng máy rè.”"),
        ScriptBlock(id=str(uuid4()), kind="dialogue", speaker="Nam", text="Ừ."),
    ]
    before = p.model_dump()

    class Provider:
        metadata = ProviderMetadata("fake", "writer", {})

        def request_structured(self, request):
            output = request.response_model.model_validate({
                "heading": script.scenes[1].heading, "translations": [], "dialogue": [
                    {"speaker": speaker, "text": unusable, "after_action": 1},
                    {"speaker": "Hạnh", "text": "Hạnh: 'Em cứ từ từ.'", "after_action": 1},
                    {"speaker": "Hạnh", "text": "Em cứ từ từ!", "after_action": 1},
                    {"speaker": "Nam", "text": "Ừ.", "after_action": 1},
                ],
            })
            return StructuredResult(output=output, model="writer")

    scene = write_scene(p, Provider()).scene
    assert [(block.kind, block.speaker, block.text) for block in scene.blocks] == [
        ("action", "", case["scenes"][1]["action"]),
        ("dialogue", "Hạnh", "Em cứ từ từ."),
        ("dialogue", "Nam", "Ừ."),
    ]
    assert p.model_dump() == before


def test_explicit_silence_conflicting_with_two_turns_stops_before_model():
    p=proposal(CASES[0]);p.source_screenplay.source_outline.source.context.constraints.append('Hoàn toàn không thoại.')
    provider=CompositionProvider()
    with pytest.raises(SceneSourceConflict):write_scene(p,provider)
    assert not provider.requests


def test_only_positive_unambiguous_author_voice_is_used():
    p=proposal(CASES[0]);ctx=p.source_screenplay.source_outline.source.context
    ctx.constraints=['Không cho mẹ xưng tôi. Mẹ xưng mẹ. Con gái xưng con.']
    assert speaker_voices(p,['Mẹ','Con gái'])=={'Mẹ':'mẹ','Con gái':'con'}
    ctx.constraints.append('Mẹ xưng tôi.')
    assert speaker_voices(p,['Mẹ','Con gái'])=={'Con gái':'con'}


@pytest.mark.parametrize('voice',['chúng tôi','em trai','Minh'])
def test_unsupported_voice_is_not_shortened_or_treated_as_a_pronoun(voice):
    p=proposal(CASES[0]);ctx=p.source_screenplay.source_outline.source.context
    ctx.constraints[1]=f'Mỗi cảnh có hai câu thoại: mẹ nói một câu, con gái đáp một câu. Mẹ xưng {voice}, con gái xưng con.'
    assert not can_compose(p)


class SpeechProvider:
    metadata=ProviderMetadata('ollama','qwen2.5:7b',{'num_ctx':16384})
    def __init__(self,text):self.text=text;self.calls=0
    def request_structured(self,request):
        self.calls+=1; data=json.loads(request.input_text)
        output={'heading':request.response_model.model_json_schema()['properties']['heading']['const'],'translations':[],
                'dialogue':{'line_1':dict(speaker='Mẹ',after_action=len(data['fixed_action_beats']),text=self.text),
                            'line_2':dict(speaker='Con gái',after_action=len(data['fixed_action_beats']),text='Con cần thêm thời gian, mẹ.')}}
        return StructuredResult(output=Unchecked(data=output),model='qwen2.5:7b',raw_output=json.dumps(output,ensure_ascii=False))


@pytest.mark.parametrize('text',['Tôi chưa sẵn sàng.','Con, tôi có thể chờ.','Con chưa biết, mẹ ạ.','Mẹ ơi, con chưa biết.',
    'Mẹ đặt vé tàu lên bàn bếp.','Con gái nhận vé rồi cất vào túi áo.',
    'Mẹ đặt vé tàu lên bàn bếp. Con thấy thế nào?'])
def test_free_text_frame_is_rejected_without_repair_or_retry(text):
    p=proposal(CASES[0]);before=p.model_dump(mode='json');provider=SpeechProvider(text)
    with pytest.raises(MalformedProviderResponseError) as failure:write_scene(p,provider)
    assert text in failure.value.raw_output and provider.calls==1
    assert p.model_dump(mode='json')==before


@pytest.mark.parametrize('text',['Tôi chưa sẵn sàng.','Mẹ ơi, con chưa biết.',
    'Mẹ đặt vé tàu lên bàn bếp. Con thấy thế nào?'])
def test_legacy_free_speech_guards_remain_active(text):
    request,beats=composition_request(proposal(CASES[0]),'Vietnamese')
    data=json.loads(request.input_text);data['dialogue_options']={}
    output=SceneComposition(heading='Bếp',translations=[],dialogue=[dict(after_action=1,speaker='Mẹ',text=text)])
    before=output.model_dump()
    with pytest.raises(ValueError):render_composition(output,beats,'Vietnamese',data)
    assert output.model_dump()==before


def test_author_custom_self_reference_is_not_replaced_by_family_default():
    p=proposal(CASES[0]);ctx=p.source_screenplay.source_outline.source.context
    ctx.constraints[1]='Mỗi cảnh có hai câu thoại: mẹ nói một câu, con gái đáp một câu. Mẹ xưng tôi, con gái xưng con.'
    result=write_scene(p,CompositionProvider())
    assert result.scene.blocks[1].text=='Con, tôi nghe đây.'


def test_explicit_address_overrides_family_defaults():
    p=proposal(CASES[1]);voices=speaker_voices(p,['Hạnh','Nam'])
    assert voices=={'Hạnh':'chị','Nam':'em'}
    assert speaker_addresses(p,['Hạnh','Nam'],voices)=={'Hạnh':'em','Nam':'chị'}


@pytest.mark.parametrize(("address", "expected"), [
    ("Tín là anh", {"Tín": "em", "Luân": "anh"}),
    ("Mai là anh", {"Tín": "em"}),
    ("Tín là anh, gọi Tín là bạn", {"Tín": "em"}),
])
def test_author_self_reference_and_named_address_after_comma(address, expected):
    p = proposal(CASES[0])
    p.source_screenplay.source_outline.source.context.constraints = [
        "Tín tự xưng anh, gọi Luân là em.",
        f"Luân tự xưng em, gọi {address}.",
    ]
    speakers = ["Tín", "Luân"]
    voices = speaker_voices(p, speakers)
    assert voices == {"Tín": "anh", "Luân": "em"}
    assert speaker_addresses(p, speakers, voices, use_role_defaults=False) == expected


def test_negative_or_conflicting_address_is_not_promoted_to_a_binding():
    p=proposal(CASES[0]);ctx=p.source_screenplay.source_outline.source.context
    ctx.constraints=['Mẹ xưng mẹ đừng gọi con là mẹ. Con gái xưng con.']
    voices=speaker_voices(p,['Mẹ','Con gái'])
    assert 'Mẹ' not in speaker_addresses(p,['Mẹ','Con gái'],voices)
    ctx.constraints=['Mẹ xưng mẹ gọi con. Mẹ xưng mẹ gọi bạn. Con gái xưng con.']
    assert 'Mẹ' not in speaker_addresses(p,['Mẹ','Con gái'],speaker_voices(p,['Mẹ','Con gái']))


@pytest.mark.parametrize('index',range(3))
def test_already_english_actions_are_not_translated_again(index):
    p=proposal(CASES[2],index);request,beats=composition_request(p,'English')
    data=json.loads(request.input_text)
    assert not data['translate_actions']
    assert request.response_model.model_json_schema()['properties']['translations']['maxItems']==0
    from app.application.screenplay_composition import render_composition
    output=request.response_model.model_validate({'heading':f'SCENE {index+1}','translations':[],
        'dialogue':{'line_1':{'speaker':'Mara','after_action':1,'self_reference':'I','intent':'give_space'},
                    'line_2':{'speaker':'Owen','after_action':1,'self_reference':'I','intent':'needs_time'}}})
    scene=render_composition(output,beats,'English',data)
    assert scene.blocks[0].text==CASES[2]['scenes'][index]['action']


def test_vietnamese_actions_still_require_translation_for_english_output():
    p=proposal(CASES[0]);request,beats=composition_request(p,'English')
    assert json.loads(request.input_text)['translate_actions']
    assert request.response_model.model_json_schema()['properties']['translations']['minItems']==len(beats)


def test_runner_marks_missing_or_reordered_dialogue_as_failed_contract():
    p=proposal(CASES[0]);scene=p.source_screenplay.scenes[0]
    assert not contracts(CASES[0],scene)['requested_dialogue_count']
    scene.blocks=[ScriptBlock(id=str(uuid4()),kind='dialogue',text='Con chưa biết.',speaker='Con gái'),
                  ScriptBlock(id=str(uuid4()),kind='dialogue',text='Mẹ đợi.',speaker='Mẹ')]
    checks=contracts(CASES[0],scene)
    assert checks['requested_dialogue_count'] and not checks['requested_speaker_order']


@pytest.mark.parametrize('case',CASES,ids=lambda c:c['id'])
def test_complete_sequences_keep_beats_roles_sources_and_distinct_reactions(case):
    p=proposal(case);script=p.source_screenplay;before=script.source_outline.model_dump(mode='json')
    provider=CompositionProvider();seen={}
    for index,scene in enumerate(script.scenes):
        p.source_screenplay=script.model_copy(deep=True);p.target_scene_id=scene.id
        result=write_scene(p,provider)
        assert [b.text for b in result.scene.blocks if b.kind=='action']==[case['scenes'][index]['action']]
        assert all(contracts(case,result.scene).values())
        for b in result.scene.blocks:
            if b.kind=='dialogue':
                assert b.text not in seen.setdefault(b.speaker,set());seen[b.speaker].add(b.text)
        script.scenes[index]=result.scene
    assert len(provider.requests)==len(case['scenes'])
    assert script.source_outline.model_dump(mode='json')==before


def test_ai_outline_quotes_and_missing_cast_do_not_drop_author_beats():
    case=deepcopy(CASES[0]);case['origin']='ai_proposal';p=proposal(case);script=p.source_screenplay
    source=script.source_outline
    source.scenes[0].action+=' '+case['scenes'][1]['action']
    source.scenes[1].action="Mẹ: 'Con có muốn đi không?', Con gái: 'Con chưa biết.'"
    source.scenes[2].characters='con gái';source.scenes[2].action='Con gái nhìn ra ngoài, không lên tàu.'
    before=source.model_dump(mode='json');provider=CompositionProvider()
    for index,target in enumerate(script.scenes):
        p.source_screenplay=script.model_copy(deep=True);p.target_scene_id=target.id
        assert can_compose(p)
        result=write_scene(p,provider)
        assert result.parameters['outline_reconciled']
        assert result.parameters['dialogue_mode']=='bounded-reactions-v1'
        assert result.scene.heading==f'CẢNH {index+1}'
        assert all(contracts(case,result.scene).values())
        script.scenes[index]=result.scene
    assert [b.text for s in script.scenes for b in s.blocks if b.kind=='action']==[s['action'] for s in case['scenes']]
    assert script.source_outline.model_dump(mode='json')==before
    p=proposal(case);p.source_screenplay.source_outline.scenes[0].action="Mẹ nói: 'Tôi hiểu'."
    p.source_screenplay.source_outline.provenance[next(iter(p.source_screenplay.source_outline.provenance))].author_confirmed=True
    assert not can_compose(p)


def test_reaction_exhaustion_stops_before_sending_another_model_call():
    p=proposal(CASES[0],1);pair=CASES[0]['required_speakers']
    options=reaction_options(p,pair,'Vietnamese')
    p.source_screenplay.scenes[0].blocks=[ScriptBlock(id=str(uuid4()),kind='dialogue',speaker=s,text=t)
        for s,choices in options.items() for t in choices.values()]
    provider=CompositionProvider()
    with pytest.raises(SceneSourceConflict):write_scene(p,provider)
    assert not provider.requests


def test_speaker_label_case_does_not_replay_a_previous_reaction():
    p=proposal(CASES[0],1);pair=CASES[0]['required_speakers']
    options=reaction_options(p,pair,'Vietnamese')
    p.source_screenplay.scenes[0].blocks=[ScriptBlock(id=str(uuid4()),kind='dialogue',speaker='mẹ',text=options['Mẹ']['invite'])]
    assert 'invite' not in reaction_options(p,pair,'Vietnamese')['Mẹ']
