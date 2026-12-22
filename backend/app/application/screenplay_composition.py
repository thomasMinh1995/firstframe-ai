"""Conservative first-draft composition for the local Qwen 7B profile."""
import json
import re
from pathlib import Path
from typing import Annotated, Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, create_model

from app.api.schemas.provenance import TextProvenance
from app.api.schemas.screenplays import SceneWritingResult
from app.application.ai_provider import StructuredRequest
from app.application.generated_language import bilingual_ai_enabled, classify, QUOTES
from app.application.screenplay_context import UNANSWERED_QUESTIONS_RULE
from app.application.provenance import draft_fields, scene_fields
from app.application.language import detect_response_language, resolve_response_language
from app.application.review_opposition import character_mentions, normalized, contains, NEGATION

PROMPT = Path(__file__).resolve().parents[3] / 'domains/short-film/prompts/screenplay_composition_prompt.md'
VERB = re.compile(r'\b(?:đặt|đưa|nhận|cầm|lấy|mở|đóng|put|puts|give|gives|take|takes|hold|holds|open|opens|close|closes)\b')
BOUNDARY = re.compile(r'\b(?:lên|xuống|trên|vào|ra|cạnh|bên|trước|sau|ở|rồi|và|nhưng|on|onto|in|at|to|before|after|then|and|but)\b')
TURN_REQUEST = re.compile(r'\b(cha|bố|con gái|con trai|chị|em)\s+(?:nói|đáp)\s+(?:một|1)\s+câu\b')
PRODUCTION_ONLY = re.compile(r'(?i)^(?:phim(?: ngắn)?|(?:a )?short film)\s+(?:dài\s+)?(?:\d+|một|hai|ba|bốn|năm|sáu|one|two|three|four|five|six)\s*(?:phút|giây|minutes?|seconds?)\s*[.!?]?$')
VISIBLE = re.compile(r'\b(ngồi|đứng|uống|đi|bước|nhìn|kéo|đẩy|nghiêng|sit|sits|stand|stands|drink|drinks|walk|walks|look|looks|pull|pulls|push|pushes|tilt|tilts)\b')
QUOTED = re.compile(r'''["“”]|(?:^|[\s(])'[^'\n]+'(?=$|[\s).,;!?])''')
SILENCE = re.compile(r'\b(?:không(?: có)? (?:lời )?thoại|không ai nói(?: gì)?|no dialogue|without dialogue)(?=\s*(?:[.!?,;]|$))|\bim lặng suốt cảnh\b')


class SceneSourceConflict(ValueError):
    pass


class DialogueTurn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    after_action: int = Field(ge=0, le=100)
    speaker: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=10000)


class BoundDialogueTurn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    after_action: int = Field(ge=0, le=100)
    speaker: str
    self_reference: str
    intent: Literal['uncertain', 'needs_time', 'will_wait']


UTTERANCE_SUFFIXES = {
    'Vietnamese': {'uncertain':'chưa biết phải nói thế nào.', 'needs_time':'cần thêm thời gian.', 'will_wait':'có thể chờ.'},
    'English': {'uncertain':'am not sure what to say.', 'needs_time':'need more time.', 'will_wait':'can wait.'},
}

# Non-event reactions cannot move props, repeat movement or decide an open outcome.
REACTIONS = {
    'Vietnamese': (
        {'invite':'{Other}, {self} nghe đây.', 'unhurried':'{Self} không muốn giục {other}.',
         'uncertain':'{Self} chưa biết bắt đầu thế nào.', 'give_space':'{Other} cứ nghĩ thêm một chút.',
         'listening':'{Self} muốn nghe {other} nói.', 'no_pressure':'{Self} không cần câu trả lời ngay.'},
        {'needs_time':'{Self} cần thêm một chút thời gian, {other}.', 'thinking':'{Self} vẫn đang nghĩ, {other}.',
         'uncertain':'{Self} chưa biết trả lời thế nào, {other}.', 'acknowledge':'{Self} nghe rồi, {other}.',
         'think_it_through':'{Self} muốn nghĩ kỹ hơn, {other}.', 'no_answer_yet':'{Self} chưa có câu trả lời, {other}.'}),
    'English': (
        {'invite':'What are you thinking?', 'unhurried':"I don't want to rush you.",
         'uncertain':"I'm not sure where to start.", 'give_space':'You can take your time.',
         'listening':'I want to hear what you think.', 'no_pressure':"You don't have to answer right now."},
        {'needs_time':'I need a little more time.', 'thinking':"I'm still thinking about it.",
         'uncertain':"I don't know what to say yet.", 'acknowledge':'I hear you.',
         'think_it_through':"I'd like to think it through.", 'no_answer_yet':"I don't have an answer yet."}),
}


class SceneComposition(BaseModel):
    model_config = ConfigDict(extra='forbid')
    heading: str = Field(min_length=1, max_length=500)
    translations: list[Annotated[str, Field(min_length=1, max_length=10000)]]
    dialogue: list[DialogueTurn]


def cast_names(scenes, *, joined=False):
    separator = r'(?i)[,;/\n]|\s+(?:và|va\u0300|and|&)\s+' if joined else r'[,;/\n]'
    names = {}
    for scene in scenes:
        for name in re.split(separator, scene.characters):
            if name.strip():
                names.setdefault(normalized(name), name.strip())
    return list(names.values())


def per_scene_dialogue(proposal, reconciled=False, *, joined=False):
    """Bind two speakers only when the author explicitly requests that order per scene."""
    script = proposal.source_screenplay
    target = next(s for s in script.scenes if s.id == proposal.target_scene_id)
    source = next(s for s in script.source_outline.scenes if s.id == target.source_scene_id)
    cast = cast_names(script.source_outline.scenes if reconciled else [source], joined=joined)
    if len(cast) != 2 or len(set(map(normalized, cast))) != 2:
        return []
    context = script.source_outline.source.context
    texts = [context.idea, *context.constraints, *[a.answer for a in context.clarifications]]
    requested = set()
    for text in texts:
        text = normalized(text)
        count = re.search(r'\bmỗi cảnh\b[^.!?\n]{0,80}\bhai câu(?: thoại)?\b|\beach scene\b[^.!?\n]{0,80}\btwo (?:short )?dialogue lines\b', text)
        if (not count or NEGATION.search(count.group()) or QUOTED.search(text)
                or re.search(r'\b(có thể|may|optional)\b', count.group())):
            continue
        for first, second in (cast, cast[::-1]):
            a, b = map(lambda name: re.escape(normalized(name)), (first, second))
            order = (rf'\b{a}\s+nói (?:một câu|trước)[,; ]+{b}\s+đáp (?:một câu|sau)\b|'
                     rf'\b{a}\s+trước (?:rồi|và)\s+{b}\b|\b{a}\s+first and\s+{b}\s+second\b')
            match = re.search(order, text)
            prefix = re.split(r'[.;!?]', text[:match.start()])[-1] if match else ''
            if match and not NEGATION.search(prefix) and not contains(prefix, 'đừng'):
                requested.add((first, second))
    if len(requested) == 1 and any(re.fullmatch(
            r'(?:hoàn toàn\s+)?không(?: có| lời)? thoại|(?:strictly )?no dialogue|without dialogue', clause.strip())
            for text in texts for clause in re.split(r'[,;.!?]', normalized(text))):
        raise SceneSourceConflict('Yêu cầu hai lượt thoại mâu thuẫn với yêu cầu im lặng; hãy chọn lại trước khi viết.')
    return list(next(iter(requested))) if len(requested) == 1 else []


def speaker_statements(proposal):
    context = proposal.source_screenplay.source_outline.source.context
    return [clause for text in [context.idea, *context.constraints, *[a.answer for a in context.clarifications]]
            if not QUOTED.search(text)
            for sentence in re.split(r'[.!?]', normalized(text))
            if not re.search(r'\b(có thể|nếu|hoặc|hay là|thử cho|ví dụ)\b', sentence)
            for clause in re.split(r';|,(?!\s*gọi\s+[\w ]+\s+là\b)', sentence)]


def speaker_voices(proposal, speakers):
    clauses = speaker_statements(proposal)
    voices = {}
    for speaker in speakers:
        choices = {match.group(1) for clause in clauses
                   if (match := re.search(rf'\b{re.escape(normalized(speaker))}\s+(?:tự\s+)?xưng\s+(\w+)\b(?=\s*(?:,|gọi\b|và\b|với\b|đừng\b|$))', clause))
                   and not NEGATION.search(clause[:match.start()]) and not contains(clause[:match.start()], 'đừng')}
        if len(choices) == 1:
            voices[speaker] = choices.pop()
    return voices


def speaker_addresses(proposal, speakers, voices, *, use_role_defaults=True):
    clauses = speaker_statements(proposal)
    addresses = {}
    for speaker in speakers:
        peer = next((other for other in speakers if other != speaker), None) if len(speakers) == 2 else None
        choices = set()
        mentions_call = False
        for clause in clauses:
            own = re.search(rf'\b{re.escape(normalized(speaker))}\s+(?:tự\s+)?xưng\s+\w+\b', clause)
            if own:
                suffix = clause[own.end():]
                linked = suffix.lstrip().startswith(',')
                if linked:
                    mentions_call = True
                    call = re.fullmatch(r'\s*,\s*gọi\s+([\w ]+?)\s+là\s+(\w+)\s*', suffix)
                    if not call or peer is None or normalized(call[1]) != normalized(peer):
                        continue
                else:
                    call = re.search(r'\bgọi(?:\s+.+?\s+là)?\s+(\w+)\b', suffix.split(',', 1)[0])
                mentions_call |= call is not None
                if call and not NEGATION.search(clause[:own.start()]+suffix[:call.start()]) and not contains(suffix[:call.start()], 'đừng'):
                    choices.add(call[2] if linked else call[1])
        if len(choices) == 1:
            addresses[speaker] = choices.pop()
        elif use_role_defaults and not mentions_call and peer is not None:
            pair = {voices.get(speaker), voices.get(peer)}
            if pair in ({'mẹ','con'},{'cha','con'},{'bố','con'},{'chị','em'}):
                addresses[speaker] = voices[peer]
            elif normalized(peer) in {'mẹ','cha','bố','con gái','con trai','chị','em'}:
                addresses[speaker] = 'con' if normalized(peer).startswith('con ') else normalized(peer)
    return addresses


class RequiredRequest(NamedTuple):
    speaker: str
    listener: str
    address: str
    words: str
    response_verb: str
    ending: tuple[str, str] | None


def required_request(proposal, source, speakers, addresses):
    """Bind an authored Vietnamese request beat followed by the named listener's action."""
    outline = proposal.source_screenplay.source_outline
    origin = outline.provenance.get(f'm2:{source.id}:action', TextProvenance())
    context = outline.source.context
    author_text = [context.idea, *context.constraints, *[a.answer for a in context.clarifications],
                   proposal.instructions]
    if not origin.is_author_choice or len(speakers) != 2 or any(SILENCE.search(normalized(t)) for t in author_text):
        return None
    beats = sentences(source.action)
    ending = re.fullmatch(r'cắt trước khi ([^.!?]+?) ((?:qua|rời|mở|chạm|đóng) [^.!?]+)\.',
                          normalized(beats[-1])) if beats else None
    matches = []
    for speaker, listener in (speakers, speakers[::-1]):
        pattern = rf'{re.escape(speaker)} (?:lên tiếng )?(?:xin|nhờ) {re.escape(listener)} ([^,;.!?]+)\.'
        response = rf'{re.escape(listener)} (\w+)\b'
        for request, reply in zip(beats, beats[1:]):
            turn = re.fullmatch(pattern, request, re.IGNORECASE)
            reaction = re.match(response, reply, re.IGNORECASE)
            if turn and reaction and not QUOTED.search(turn[1]):
                # Permission or refusal leaves the actor unresolved in this form.
                if re.match(r'(?i)(?:cho|phép|để|đừng|không|tự)\b', turn[1]):
                    continue
                matches.append(RequiredRequest(speaker, listener, addresses.get(speaker, listener),
                                               turn[1], reaction[1], (ending[1], ending[2]) if ending else None))
    return matches[0] if len(matches) == 1 else None


def validate_required_request(blocks, request):
    receiver = '|'.join(re.escape(normalized(s)) for s in (request.address, request.listener))
    words = re.escape(normalized(request.words))
    speech = re.compile(rf'(?:^|[.!?]\s*)(?:(?:{receiver})(?: ơi)?[, ]+)?'
                        rf'(?:có thể )?{words}\b[^.!?]*(?:\bkhông\s*\?|\bgiúp\b)')
    response = rf'(?:^|[.!?]\s*){re.escape(normalized(request.listener))}\b[^.!?]*\b{re.escape(normalized(request.response_verb))}\b'
    if request.ending:
        subject, event = map(re.escape, request.ending)
        verb = re.escape(request.ending[1].split()[0])
        # A short modifier may clarify the subject, but another action or clause cannot supply its negation.
        modifier = rf'(?:(?!\b(?:đã|và|nhưng|{verb})\b)[^,.!?;]){{0,80}}'
        endpoint = rf'\b{subject}\b{modifier}\bchưa {event}\b'
        if blocks[-1].kind != 'action' or not re.search(endpoint, normalized(blocks[-1].text)):
            raise ValueError('The final action must preserve the author’s cutoff.')
    said = False
    for block in blocks:
        text = normalized(block.text)
        if block.kind == 'dialogue' and normalized(block.speaker) == normalized(request.speaker):
            said = said or speech.search(text) is not None
        if block.kind == 'action' and re.search(response, text):
            if said:
                return
            break
    raise ValueError('The authored request must be spoken to the listener before their action.')


def reaction_options(proposal, pair, language):
    voices = speaker_voices(proposal, pair)
    addresses = speaker_addresses(proposal, pair, voices)
    if language == 'Vietnamese':
        pronouns = {'mẹ','cha','bố','con','chị','em','tôi','tao','tớ','mình','cháu','cô','chú','bác','ông','bà','anh','cậu','bạn','mày'}
        if (set(voices) != set(pair) or set(addresses) != set(pair)
                or any(v not in pronouns for v in [*voices.values(), *addresses.values()])):
            return {}
    index = next(i for i,s in enumerate(proposal.source_screenplay.scenes) if s.id == proposal.target_scene_id)
    previous = [b for s in proposal.source_screenplay.scenes[:index] for b in s.blocks if b.kind == 'dialogue']
    result = {}
    for i, speaker in enumerate(pair):
        own, other = voices.get(speaker,''), addresses.get(speaker,'')
        options = {key: text.format(self=own, Self=own.capitalize(), other=other, Other=other.capitalize())
                   for key,text in REACTIONS[language][i].items()}
        result[speaker] = {key:text for key,text in options.items()
                           if not any(normalized(b.speaker) == normalized(speaker) and b.text == text for b in previous)}
        if not result[speaker]:
            raise SceneSourceConflict('Đã dùng hết phản hồi ngắn; hãy viết hoặc review thoại riêng cho cảnh này.')
    return result


def preserve_continuation_actions(proposal, source, index, language):
    script = proposal.source_screenplay
    return (
        language == 'Vietnamese' and proposal.scope == 'scene' and index > 0
        and not proposal.instructions.strip() and not script.scenes[index].blocks
        and any(block.kind == 'action' and block.text.strip() for block in script.scenes[index-1].blocks)
        and script.source_outline.provenance.get(f'm2:{source.id}:action', TextProvenance()).is_author_choice
        and 0 < len(sentences(source.action)) <= 100
    )


def can_compose(proposal, language=None, *, preserve_actions=False, joined=False):
    if proposal.scope != 'scene':
        return False
    script = proposal.source_screenplay
    target = next(s for s in script.scenes if s.id == proposal.target_scene_id)
    source = next(s for s in script.source_outline.scenes if s.id == target.source_scene_id)
    if source.staging_choices or source.keep_or_avoid.strip() or source.viewer_intent.strip():
        return False
    if re.search(
            r'(?i)\b(thêm|bớt|đổi|thay|sửa|xoá|xóa|chuyển|add|remove|replace|rewrite|change)\b', proposal.instructions):
        return False
    instruction = normalized(proposal.instructions).replace('kết mở','')
    for clause in re.split(r'[,.!?;]', instruction):
        events = list(VERB.finditer(clause)) + list(VISIBLE.finditer(clause)) + list(re.finditer(r'\b(rời|chạm|ôm|leave|touch|hug)\b', clause))
        if any(not NEGATION.search(clause[:event.start()]) and not contains(clause[:event.start()], 'đừng') for event in events):
            return False  # Action/performance changes need the expressive writer, not fixed beats.
    texts = [script.source_outline.source.context.idea, *script.source_outline.source.context.constraints,
             *[a.answer for a in script.source_outline.source.context.clarifications], proposal.instructions]
    if not preserve_actions and any(QUOTED.search(text) for text in texts):
        return False
    if not all(b.kind == 'action' and b.text.strip() in source.action
               and not script.provenance.get(f'block:{b.id}:text', TextProvenance()).is_author_choice
               for b in target.blocks):
        return False
    beats, reconciled = (sentences(source.action), False) if preserve_actions else fixed_beats(proposal)
    action = ' '.join(beats)
    if not action or not (VERB.search(normalized(action)) or VISIBLE.search(normalized(action))) or QUOTED.search(action):
        return False
    pair = per_scene_dialogue(proposal, reconciled, joined=joined)
    if pair and proposal.instructions.strip():
        return False  # A scene-specific refinement needs the full writer's scope handling.
    if pair:
        lang = language or resolve_response_language(script.source_outline.source.context.idea, proposal.target_language or script.source_outline.source.response_language)
        if not reaction_options(proposal, pair, lang):
            return False
    if not pair and any(re.search(
            r'\bmỗi cảnh\b.{0,100}\b(câu|thoại)\b|\beach scene\b.{0,100}\b(dialogue|lines)\b|\b(nói|đáp)\s+(một|hai|ba|\d+)\s+câu\b',
            normalized(text)) for text in texts[:-1]):
        return False  # Unknown counts/order must not silently become zero dialogue.
    if not pair and not preserve_actions and any(re.search(r'\bxưng\s+(?!hô\b)\w+|\b(dùng|gọi|use|address)\b.{0,40}\b(tôi|bạn)\b|\bgọi\b.{1,40}\blà\b', clause)
           and not NEGATION.search(clause) and not contains(clause, 'đừng')
           for text in texts for clause in re.split(r'[,.!?;]|\b(nhưng|mà|but)\b', normalized(text)) if clause):
        return False
    if TURN_REQUEST.search(normalized(proposal.instructions)) and not re.search(
            r'\b(chưa quyết định|chưa biết|kết mở|undecided|open ending|unsure)\b', normalized(' '.join(texts))):
        return False
    requested_roles = TURN_REQUEST.findall(normalized(proposal.instructions))
    if requested_roles and not all(any(contains(t, role) for t in texts[:-1]) for role in requested_roles):
        return False
    return True


def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text.strip()) if s.strip()]


def actor_events(text, characters):
    """Only explicit actors, literal positive verb/object pairs; never resolve pronouns."""
    names = {normalized(name.strip()) for name in re.split(r'[,;/\n]', characters) if name.strip()}
    def actors_in(prefix):
        resolved = set()
        for mention in character_mentions(prefix, characters):
            matches = {name for name in names if mention in {
                name, re.sub(r'\s+\d{1,3}\s+tuổi$', '', name)}}
            if len(matches) != 1:
                return set()  # Ambiguous short names cannot establish an actor conflict.
            resolved.update(matches)
        return resolved
    for sentence in re.split(r'[.!?;]', normalized(text)):
        previous = set()
        for clause in sentence.split(','):
            matches = list(VERB.finditer(clause))
            if not matches:
                previous = actors_in(clause)
                continue
            for match in matches:
                prefix = clause[:match.start()].strip()
                actors = actors_in(prefix)
                if not prefix:
                    actors = previous
                if (len(actors) != 1 or NEGATION.search(prefix)
                        or re.search(r'\b(?:muốn|nếu|có thể|chuẩn bị|định|want|wants|if|might|could|preparing|planning)\b', prefix)):
                    previous = set()
                    continue
                predicate = BOUNDARY.split(clause[match.start():], maxsplit=1)[0].strip()
                if len(predicate.split()) >= 3:
                    yield predicate, next(iter(actors))
                previous = actors


def author_sequence(author, count):
    parts = [s for s in sentences(author.idea) if not PRODUCTION_ONLY.fullmatch(s)]
    if len(parts) < count or not all(VERB.search(normalized(s)) or VISIBLE.search(normalized(s)) for s in parts):
        return None
    return [parts[i*len(parts)//count:(i+1)*len(parts)//count] for i in range(count)]


def fixed_beats(proposal):
    script = proposal.source_screenplay
    outline = script.source_outline
    author = outline.source.context
    texts = [author.idea, *author.constraints, *[a.answer for a in author.clarifications]]
    conflict = False
    for scene in outline.scenes:
        origin = outline.provenance.get(f'm2:{scene.id}:action', TextProvenance())
        if origin.origin != 'ai_proposal' or origin.is_author_choice:
            continue
        characters = ', '.join(name.strip() for name in re.split(r'[,;/\n]', scene.characters)
                               if name.strip() and any(contains(t, normalized(name.strip())) for t in texts))
        if not characters:
            continue
        facts = {}
        for text in texts:
            for predicate, actor in actor_events(text, characters):
                facts.setdefault(predicate, set()).add(actor)
        if any(predicate in facts and len(facts[predicate]) == 1 and actor not in facts[predicate]
               for predicate, actor in actor_events(scene.action, characters)):
            conflict = True
    target = next(s for s in script.scenes if s.id == proposal.target_scene_id)
    source = next(s for s in outline.scenes if s.id == target.source_scene_id)
    count = len(script.scenes)
    index = next(i for i, s in enumerate(script.scenes) if s.id == target.id)
    sequence = author_sequence(author, count)
    # A complete, concrete author brief must survive an AI outline that omits beats.
    # Never repartition human/legacy choices or an already-written screenplay.
    fresh_ai = not (outline.version != 1 or script.version != 1
            or any(p.is_author_choice for p in script.provenance.values())
            or any(p.is_author_choice for p in outline.source.draft_provenance.values())
            or any(p.is_author_choice for p in outline.provenance.values())
            or any(s.blocks and (i >= index
                       or sequence is None or [b.text for b in s.blocks if b.kind == 'action'] != sequence[i])
                   for i, s in enumerate(script.scenes))
            or any((p := outline.provenance.get(f'm2:{s.id}:action', TextProvenance())).origin != 'ai_proposal'
                   or p.is_author_choice for s in outline.scenes))
    if not conflict and not (sequence and fresh_ai):
        return sentences(source.action), False
    if not fresh_ai:
        raise SceneSourceConflict('Dàn cảnh AI mâu thuẫn người thực hiện; hãy review nguồn trước khi viết cảnh.')
    if not sequence:
        raise SceneSourceConflict('Chưa đủ nhịp tác giả để sửa dàn cảnh AI an toàn; hãy review nguồn trước khi viết cảnh.')
    return sequence[index], True


def translation_numbers(beats, language):
    """Keep uncertain fragments intact. Request only identifiable foreign beats, in order."""
    numbers = []
    for i, beat in enumerate(beats, 1):
        text = QUOTES.sub(" ", beat)
        signal = {"en": "English", "vi": "Vietnamese"}.get(classify(text)) or detect_response_language(text)
        if signal and signal != language:
            numbers.append(i)
    return numbers


SPEECH_HINTS = {
    "required": "Include at least one short line by a character in this scene.",
    "optional": "Use natural dialogue if it fits this scene. A silent scene is also valid.",
    "silent": "This scene must be silent. Return dialogue=[].",
}
NEED_DIALOGUE = re.compile(
    r"(?:include|write|add|must (?:include|have)) (?:some |a |short )?(?:dialogue|conversation)|"
    r"dialogue (?:is )?(?:required|mandatory)|"
    r"(?:cần có|phải có|thêm|viết|bắt buộc có) (?:lời |hội )?thoại"
)


def speech_mode(rows, position, single):
    from app.application.bilingual_continuity import silent
    from app.application.intent_validation import IntentConflict

    # A film-wide request for dialogue does not require a line in every scene.
    need = any(not r.uncertain and (single or r.scene == position + 1)
               and any(NEED_DIALOGUE.fullmatch(part.strip()) for part in
                       re.split(r",|\s+(?:và|and|nhưng|but)\s+", normalized(QUOTES.sub(" … ", r.text)).rstrip(".!;")))
               for r in rows)
    if silent(rows):
        if need:
            raise IntentConflict("screenplay_generation", "dialogue", position + 1)
        return "silent"
    return "required" if need else "optional"


def composition_request(proposal, language, *, preserve_actions=False, speech=None):
    script = proposal.source_screenplay
    outline = script.source_outline
    context = outline.source
    index = next(i for i, s in enumerate(script.scenes) if s.id == proposal.target_scene_id)
    source = next(s for s in outline.scenes if s.id == script.scenes[index].source_scene_id)
    beats, reconciled = (sentences(source.action), False) if preserve_actions else fixed_beats(proposal)
    if not beats or len(beats) > 100:
        raise SceneSourceConflict('Cảnh cần có 1–100 nhịp nguồn không rỗng trước khi viết.')
    author_text = '\n'.join([context.context.idea, *context.context.constraints,
                             *[a.answer for a in context.context.clarifications]])
    roles = TURN_REQUEST.findall(normalized(proposal.instructions))
    roles = roles if len(set(roles)) == len(roles) and all(contains(author_text, r) for r in roles) else []
    turn_type = list[DialogueTurn]
    turn_field = Field(max_length=0)
    optional_dialogue = False
    pair = per_scene_dialogue(proposal, reconciled, joined=bool(speech))
    if speech == "silent" and (pair or roles):
        raise SceneSourceConflict("Cảnh vừa yêu cầu thoại vừa cấm thoại. Hãy kiểm tra nguồn trước khi viết.")
    speakers = pair or (cast_names([source], joined=bool(speech)) if preserve_actions or speech else [])
    voices = speaker_voices(proposal, speakers)
    addresses = speaker_addresses(proposal, speakers, voices, use_role_defaults=bool(pair)) if len(speakers) == 2 else {}
    trial = bilingual_ai_enabled()
    if trial and language == "English":
        voices, addresses = {}, {}
    reactions = reaction_options(proposal, pair, language) if pair else {}
    if pair:
        if not reactions:
            raise SceneSourceConflict('Chưa đủ thông tin xưng hô để dựng hai lượt thoại; hãy review nguồn.')
        lines = {}
        for i, speaker in enumerate(pair):
            line = create_model(f'ReactionLine{i+1}', __base__=BoundDialogueTurn,
                                speaker=(Literal[speaker], ...), after_action=(Literal[len(beats)], ...),
                                self_reference=(Literal[voices.get(speaker,'I')], ...),
                                intent=(Literal[tuple(reactions[speaker])], ...))
            lines[f'line_{i+1}'] = (line, ...)
        turn_type = create_model('RequestedConversation', __config__=ConfigDict(extra='forbid'), **lines)
        turn_field = Field()
    elif roles:
        lines = {}
        for i, role in enumerate(roles):
            speaker = ({'cha':'Father','bố':'Father','con gái':'Daughter','con trai':'Son','chị':'Older sister','em':'Younger sibling'}[role]
                       if language == 'English' else role.capitalize())
            pronoun = 'I' if language == 'English' else 'Con' if role.startswith('con ') else speaker
            line = create_model(f'RequestedLine{i+1}', __base__=BoundDialogueTurn,
                                speaker=(Literal[speaker], ...), self_reference=(Literal[pronoun], ...),
                                after_action=(Literal[min(i+1, len(beats))], ...))
            lines[f'line_{i+1}'] = (line, ...)
        turn_type = create_model('RequestedDialogue', __config__=ConfigDict(extra='forbid'), **lines)
        turn_field = Field()
    elif speech in ("required", "optional") or (
        speech is None and preserve_actions and not any(SILENCE.search(normalized(text)) for text in author_text.splitlines())
    ):
        optional_dialogue = speech is None
        turn_field = Field(min_length=1 if speech == "required" else None, max_length=100)
        if speakers:
            turn_type = list[create_model('ContinuationLine', __base__=DialogueTurn,
                speaker=(Literal[tuple(speakers)], ...), after_action=(int, Field(ge=0, le=len(beats))))]
    elif speech is None and (re.search(r'(?i)\b(thoại|dialogue|conversation|tranh luận|trò chuyện|talk|argue)\b', proposal.instructions)
          and not re.search(r'(?i)\b(có thể|may|optional)\b', proposal.instructions)
          and not re.search(r'(?i)\b(không|no|without)\b.{0,25}\b(thoại|dialogue|speech)\b', proposal.instructions)):
        turn_field = Field(max_length=100)
    heading = (f'SCENE {index+1}' if language == 'English' else f'CẢNH {index+1}' if reconciled
               else script.scenes[index].heading.strip() or source.title.strip() or f'CẢNH {index+1}')
    heading_type = Literal[heading]
    if trial:
        numbers = translation_numbers(beats, language)
        translate_actions = bool(numbers)
        translation_count = len(numbers)
    else:
        translate_actions = language == 'English' and detect_response_language(' '.join(beats)) != 'English'
        translation_count = len(beats) if translate_actions else 0
    result_model = create_model('QwenSceneComposition', __base__=SceneComposition,
        heading=(heading_type, ...), translations=(list[Annotated[str, Field(min_length=1, max_length=10000)]],
            Field(min_length=translation_count, max_length=translation_count)),
        dialogue=(turn_type, turn_field))
    plan = draft_fields(context.draft)
    authored_plan = {k:v for k,v in plan.items()
                     if context.draft_provenance.get(k, TextProvenance()).is_author_choice}
    legacy_plan = {k:v for k,v in plan.items()
                   if context.draft_provenance.get(k, TextProvenance()).origin == 'legacy_unknown'}
    source_choices = {k:v for k,v in scene_fields(outline.scenes).items()
                      if outline.provenance.get(k, TextProvenance()).is_author_choice}
    unanswered = context.context.unanswered_questions()
    data = {'response_language':language, 'translate_actions':translate_actions, 'scene_number':index+1, 'total_scenes':len(script.scenes),
        'heading_source': {'text':script.scenes[index].heading,
            'origin': 'author_choice' if script.provenance.get(f'script:{script.scenes[index].id}:heading', TextProvenance()).is_author_choice
                      else script.provenance.get(f'script:{script.scenes[index].id}:heading', TextProvenance()).origin},
        'fixed_action_beats':beats, 'reconciled_ai_outline':reconciled,
        'author_intent':context.context.ai_context(), 'author_plan_fields':authored_plan,
        **({'unanswered_questions': unanswered} if unanswered else {}),
        'legacy_plan_context':legacy_plan,
        'author_scene_choices':source_choices,
        'target_scene': {'title':source.title, 'characters':source.characters,
                         'location':source.location, 'time':source.time, 'goal':source.goal} if not reconciled else {'number':index+1,'characters':pair},
        'speaker_self_references':voices, 'speaker_addresses':addresses,
        'dialogue_options':reactions,
        **({'optional_dialogue': True} if optional_dialogue else {}),
        'future_scene_actions':([' '.join(s) for s in author_sequence(context.context, len(script.scenes))[index+1:]]
                                if reconciled else [s.action for s in outline.scenes[index+1:]]),
        'previous_scenes':[s.model_dump(exclude={'id','source_scene_id'}) for s in script.scenes[:index]],
        'already_completed_actions':[b.text for s in script.scenes[:index] for b in s.blocks if b.kind == 'action'],
        'author_request':proposal.instructions}
    instructions = PROMPT.read_text(encoding='utf-8')
    if trial:
        data["translate_beat_numbers"] = numbers
        instructions = instructions.replace(
            "translate each beat to English once, preserving meaning and names.",
            "translate only the beats listed in translate_beat_numbers into response_language once each, "
            "preserving meaning and names in the listed order (1 means the first beat). "
            "Return no translation for any other beat.",
        )
    if language == 'English':
        instructions = instructions.split('Vietnamese dialogue:')[0] + 'Use English for every translation and dialogue line. Preserve actual proper names; translate unnamed role labels.'
    if translate_actions:
        instructions += '\nTranslate explicit negation as explicit negation (not, not yet, without). Never replace a negative fact with hesitation, intention or uncertainty; preserve what has and has not happened.'
    if unanswered:
        instructions += UNANSWERED_QUESTIONS_RULE
    if speech and not (pair or roles):
        data["dialogue_policy"] = speech
        instructions = instructions.replace("Only produce the requested speakers and lines.", SPEECH_HINTS[speech])
    if optional_dialogue:
        instructions += (
            '\nThoại tùy chọn. Viết lời nói đời thường, ngắn, có lý do để nói ngay lúc đó: người này muốn '
            'người kia hiểu gì hoặc đang ngại điều gì? Xưng và gọi theo quan hệ tác giả đã ghi, lược đại từ '
            'nếu tự nhiên. Điền tên vào speaker, chỉ điền lời nói vào text. '
            'after_action=N nghĩa là N nhịp đầu đã xảy ra. Đừng kể lại, giao việc đã xong, '
            'chép lời cảnh trước hay nói hộ kết quả chưa xảy ra. Chừa khoảng im, có thể trả dialogue=[].'
        )
    elif preserve_actions and speech is None:
        instructions += (
            '\nContinue from the last saved scene. The application inserts all fixed_action_beats in order. '
            'If the schema allows optional dialogue, add only short reactions that fit that moment. '
            'Neither narration nor speech should replay completed actions, change who holds a prop, '
            'invent an event, or resolve the ending. When a visual beat is enough, return no dialogue.'
        )
    return StructuredRequest(stage='screenplay_generation', instructions=instructions,
        input_text=json.dumps(data,ensure_ascii=False), response_model=result_model), beats


def spoken_text(speaker, text):
    label, separator, words = text.partition(':')
    if not separator or normalized(label) != normalized(speaker):
        return text
    words = words.strip()
    if len(words) >= 2 and (words[0], words[-1]) in {('"', '"'), ("'", "'"), ('“', '”'), ('‘', '’')}:
        words = words[1:-1].strip()
    return words


def dialogue_key(speaker, text):
    words = normalized(spoken_text(speaker, text)).strip(' .!?…"\'“”‘’')
    address, separator, body = words.partition(',')
    return body.strip() if separator and address.endswith(' ơi') else words


def direct_address_problem(words: str, address: str | None) -> str | None:
    if not address:
        return None
    text = normalized(words)
    vocative = re.search(r',\s*(mẹ|cha|bố|con|chị|em)\s*(?:ạ|ơi)?[.!?]*$', text)
    vocative = vocative or re.match(r'(mẹ|cha|bố|con|chị|em)\s+(?:ạ|ơi)\s*[,!?.]', text)
    if vocative and vocative.group(1) != address:
        return 'Spoken address contradicts the author voice.'
    return None


def dialogue_problem(turn, source, action_sentences, optional):
    text = normalized(turn['text'])
    if any(normalized(s) in action_sentences for s in sentences(turn['text'])):
        return 'A spoken line repeats source action instead of speech.'
    voice = source['speaker_self_references'].get(turn['speaker'])
    chosen_voice = voice and voice != 'tôi' if optional else voice in {'mẹ','cha','bố','con','chị','em'}
    if chosen_voice and re.search(r'(?:^|[,;.!?]\s*)tôi\b', text):
        return 'Spoken self-reference contradicts the author voice.'
    return direct_address_problem(turn['text'], source['speaker_addresses'].get(turn['speaker']))


def render_composition(output, beats, language, source=None):
    if source is not None and "translate_beat_numbers" in source:
        actions = list(beats)
        for number, translated in zip(source["translate_beat_numbers"], output.translations, strict=True):
            actions[number - 1] = translated
    else:
        actions = output.translations if language == 'English' and (source is None or source['translate_actions']) else beats
    turns = list(output.dialogue.model_dump().values()) if isinstance(output.dialogue, BaseModel) else [t.model_dump() for t in output.dialogue]
    for turn in turns:
        if 'intent' in turn:
            turn['text'] = (source['dialogue_options'][turn['speaker']][turn['intent']] if source and source.get('dialogue_options')
                            else turn['self_reference'] + ' ' + UTTERANCE_SUFFIXES[language][turn['intent']])
    if any(t['after_action'] > len(actions) for t in turns):
        raise ValueError('Dialogue position is outside the fixed action beats.')
    if [t['after_action'] for t in turns] != sorted(t['after_action'] for t in turns):
        raise ValueError('Requested dialogue order must follow the action order.')
    if source:
        action_texts = [*beats, *actions, *source['already_completed_actions'], *source['future_scene_actions']]
        action_sentences = {normalized(s) for t in action_texts for s in sentences(t)}
        optional = source.get('optional_dialogue', False)
        seen = set()
        author_text = ''
        if optional:
            seen = {dialogue_key(block['speaker'], block['text'])
                    for scene in source['previous_scenes'] for block in scene['blocks'] if block['kind'] == 'dialogue'}
            author = source['author_intent']
            author_text = '\n'.join([author['idea'], *author['constraints'],
                                      *[answer['answer'] for answer in author['clarifications']]])
        kept = []
        for turn in turns:
            if optional:
                turn['text'] = spoken_text(turn['speaker'], turn['text'])
            if problem := dialogue_problem(turn, source, action_sentences, optional):
                if optional:
                    continue
                raise ValueError(problem)
            if optional:
                key = dialogue_key(turn['speaker'], turn['text'])
                # shortcut: compare literal speech and retain short acknowledgments that can naturally recur.
                if not key or (len(key.split()) >= 4 and key in seen and not contains(author_text, key)):
                    continue
                seen.add(key)
            kept.append(turn)
        turns = kept
    blocks = []
    for index in range(len(actions)+1):
        if index:
            blocks.append({'kind':'action','text':actions[index-1],'speaker':''})
        blocks.extend({'kind':'dialogue','text':t['text'],'speaker':t['speaker']}
                      for t in turns if t['after_action'] == index)
    return SceneWritingResult(scene={'heading':output.heading, 'blocks':blocks}).scene
