"""Read the frozen selection, never the live draft. No rewriting or inferred v1 grades."""
from collections import Counter
import re
import unicodedata

from app.application.film_duration import target_for
from app.application.generated_language import QUOTES
from app.application.outline_cuts import author_texts, closing_quotes
from app.application.review_opposition import normalized
from app.application.scene_development import gesture_key, performed_seconds
from app.application.scene_dialogue import evidence_slot, premature_result, quiet_scene, resolved_obstruction
from app.application.screenplay_composition import cast_names, dialogue_key, sentences
from app.application.screenplay_pdf import printable, selection_title
from app.application.short_film_beats import ONLY_DIALOGUE, _family_roles, _split_closing


def suspect(text):
    # Remove tone marks, retaining vowel shapes. Only flag unlikely Vietnamese pairs.
    word = "".join(c for c in unicodedata.normalize("NFD", text.casefold())
                   if c not in "\u0300\u0301\u0303\u0309\u0323")
    return any(not token.isascii() and re.search(r"[eêâă]i", plain)
               for token, plain in zip(text.split(), unicodedata.normalize("NFC", word).split()))


def timing(scene, cast):
    # An explicit simultaneous beat extends the previous interval at most once.
    elapsed = previous = 0
    for block in scene.blocks:
        if block.kind == "dialogue":
            previous = len(block.text.split()) * 60 / 190
            elapsed += previous
            continue
        for line in sentences(block.text):
            words = normalized(line)
            pause = re.search(r"\b(?:im lặng|lặng đi|ngừng|dừng lại|lặng im) (\d{1,3}) giây[.!]?$", words)
            seconds = int(pause[1]) if pause else performed_seconds([line], cast)
            if words.startswith(("đồng thời,", "cùng lúc,", "cùng lúc đó,")):
                elapsed -= previous
                seconds = max(previous, seconds)
            elapsed += seconds
            previous = seconds
    return round(elapsed)


def preflight(selection):
    script = selection.screenplay
    outline = script.source_outline
    context = outline.source.context
    texts = author_texts(context)
    locks = closing_quotes(context)
    target = target_for(context)
    sources = {s.id: s for s in outline.scenes}
    warnings, violations, scenes = [], [], []
    result = dict(selection_id=selection.id, script_id=script.id, version=script.version,
                  target_seconds=[target.minimum, target.maximum] if target else None,
                  read_seconds=None, scenes=scenes, warnings=warnings, violations=violations)

    def check_text(text, ref):
        try:
            printable(text)
        except ValueError:
            violations.append(dict(ref, code="unsupported_glyph"))
        if re.search(r"[\u0180-\u01ff\u200b\ufffd]", text.replace("ơ", "").replace("ư", "")
                     .replace("Ơ", "").replace("Ư", "")):
            warnings.append(dict(ref, code="unusual_character"))
        if selection.document_language != "en" and suspect(text):
            warnings.append(dict(ref, code="spelling"))

    if [s.source_scene_id for s in script.scenes] != list(sources):
        violations.append(dict(code="scene_order"))
    check_text(selection_title(selection), {"field": "title"})
    for number, scene in enumerate(script.scenes, 1):
        check_text(scene.heading, {"scene": number, "field": "heading"})
        source = sources.get(scene.source_scene_id)
        cast = cast_names([source], joined=True) if source else []
        voices, _ = _family_roles(cast, texts, {}, {}) if len(cast) == 2 else ({}, {})
        blocks = scene.blocks
        actions = [{"action": b.text} for b in blocks if b.kind == "action"]
        scenes.append(dict(scene=number, id=scene.id, estimated_seconds=timing(scene, cast),
                           silent=not any(b.kind == "dialogue" for b in blocks),
                           last_block=blocks[-1].id if blocks else None))
        if not source or not blocks:
            violations.append(dict(scene=number, code="missing_scene_source"))
            continue

        def gesture(line):
            return re.sub(r"\b(nhìn|quan sát) (?:chiếc|cái) ", r"\1 ", gesture_key(line, cast, {}))

        expected = Counter(gesture(s) for s in sentences(source.action))
        heard, seen, slot = {}, {}, 0
        for block in blocks:
            ref = dict(scene=number, block=block.id)
            check_text(block.text, ref)
            if block.kind == "action":
                for line in sentences(block.text):
                    key = gesture(line)
                    expected[key] -= 1
                    if key in seen and expected[key] < 0:
                        warnings.append(dict(ref, code="repeated_action", previous=seen[key]))
                    seen[key] = block.id
                slot += 1
                continue
            check_text(block.speaker, dict(ref, field="speaker"))
            key = (block.speaker, dialogue_key(block.speaker, block.text))
            if key in heard:
                warnings.append(dict(ref, code="repeated_line", previous=heard[key]))
            heard[key] = block.id
            words = normalized(block.text)
            if premature_result(words, actions, slot):
                warnings.append(dict(ref, code="early_result"))
            if slot:
                before = normalized((sentences(actions[slot - 1]["action"]) or [""])[-1])
                if resolved_obstruction(words, before, cast):
                    warnings.append(dict(ref, code="resolved_obstruction"))
                beats = actions + [{"action": ""}]
                voice = voices.get(block.speaker, normalized(block.speaker).partition(" ")[0])
                context_at_line = dict(approved_beats=beats, allowed_cast=cast,
                                       speaker_self_references=voices | {block.speaker: voice})
                if evidence_slot(block.model_dump(), slot, context_at_line) == slot - 1:
                    warnings.append(dict(ref, code="late_offer"))
        if heard and quiet_scene(texts, number - 1, ONLY_DIALOGUE):
            if any(b.kind == "dialogue" and b.text.strip() not in locks for b in blocks):
                warnings.append(dict(scene=number, code="check_silence"))

    result["estimated_seconds"] = sum(s["estimated_seconds"] for s in scenes)
    for quote in sorted(locks):
        final = script.scenes[-1]
        fault = dict(scene=len(scenes), block=scenes[-1]["last_block"], code="locked_line")
        uses = [b for s in script.scenes for b in s.blocks if b.text.strip() == quote
                or any(m.group(m.lastindex) == quote for m in QUOTES.finditer(b.text))]
        if (not final.blocks or uses != [final.blocks[-1]] or uses[0].kind != "dialogue"
                or uses[0].text.strip() != quote):
            violations.append(fault)
            continue
        source = sources.get(final.source_scene_id)
        if not source:
            continue
        try:
            _, lock = _split_closing(source.action, quote, cast_names([source]), texts)
        except ValueError:
            warnings.append(dict(scene=len(scenes), code="check_closing_source"))
            continue
        if uses[0].speaker != lock.speaker:
            violations.append(fault)
    return result
