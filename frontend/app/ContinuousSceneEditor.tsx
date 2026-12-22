"use client";
import { ScriptEditError } from "./screenplayEditing";
import { writerCopy } from "./writerCopy";
import { useLabels } from "./UiLanguage";
import {isComposingKey} from './inputEvents';

import {useEffect, useId, useRef, useState, type KeyboardEvent} from 'react';
import {SceneHint} from './SceneHint';
import type {ScriptBlock, ScriptScene} from './screenplayTypes';
import {checkScriptSceneEdit, mergeScriptBlock, splitScriptBlock} from './screenplayEditing';

type Part = 'action' | 'character' | 'dialogue';
type Focus = {id: string; field: 'text' | 'speaker'; position?: number};

const sceneKey = (s: ScriptScene) =>
  JSON.stringify([s.id, s.source_scene_id, s.heading, s.blocks.map(b => [b.id, b.kind, b.text, b.speaker])]);

export function ContinuousSceneEditor({scene, scope, blockLimit, onChange, hasFeedback, onFeedback}: {
  hasFeedback?: (id:string)=>boolean; onFeedback?: (opener: HTMLButtonElement, id: string)=>void;
  scene: ScriptScene; scope: string; blockLimit: number; onChange: (scene: ScriptScene) => void;
}) {
  const writerText = useLabels(writerCopy);
  const prefix = useId(), host = useRef<HTMLDivElement>(null);
  const [placeholderId, setPlaceholderId] = useState(() => crypto.randomUUID());
  const [active, setActive] = useState<{id: string; part: Part}>({id: scene.blocks[0]?.id ?? placeholderId, part: 'action'});
  const [focus, setFocus] = useState<Focus | null>(null), [error, setError] = useState<ScriptEditError | null>(null);
  const [undo, setUndo] = useState<{before: ScriptScene; after: string; scope: string} | null>(null);
  const [redo, setRedo] = useState<typeof undo>(null);
  const blocks: ScriptBlock[] = scene.blocks.length ? scene.blocks : [{id: placeholderId, kind: 'action', text: '', speaker: ''}];
  const block = blocks.find(b => b.id === active.id) ?? blocks[0];
  const part = block.kind === 'action' ? 'action' : active.id === block.id && active.part === 'character' ? 'character' : 'dialogue';
  const current = {...scene, blocks};

  useEffect(() => {
    if (!focus) return;
    const node = host.current?.querySelector<HTMLInputElement | HTMLTextAreaElement>(`[data-script-block="${focus.id}"] [data-script-field="${focus.field}"]`);
    if (node) {node.focus(); const pos = Math.min(focus.position ?? node.value.length, node.value.length); node.setSelectionRange(pos, pos);}
    setFocus(null);
  }, [focus]);

  function change(next: ScriptScene, destination?: Focus, remember = false) {
    try {checkScriptSceneEdit(next, blockLimit);} catch (caught) {if (!(caught instanceof ScriptEditError)) throw caught; setError(caught); return;}
    setRedo(null);
    if (remember) setUndo({before: structuredClone(scene), after: sceneKey(next), scope});
    if (!scene.blocks.length && next.blocks.some(b => b.id === placeholderId)) setPlaceholderId(crypto.randomUUID());
    setError(null); onChange(next);
    if (destination) setFocus(destination);
  }
  function edit(id: string, field: 'text' | 'speaker', value: string) {
    if (!scene.blocks.length && !value) return;
    change({...current, blocks: blocks.map(b => b.id === id ? {...b, [field]: value} : b)});
  }
  function convert(next: Part) {
    if (next === 'action' && block.kind === 'dialogue' && block.speaker &&
        !window.confirm(writerText("Đổi sang hành động sẽ bỏ tên người nói “{0}”; giữ nguyên nội dung. Có thể hoàn tác ngay. Tiếp tục?", block.speaker))) return;
    const kind = next === 'action' ? 'action' : 'dialogue';
    setActive({id: block.id, part: next});
    const destination: Focus = {id: block.id, field: next === 'character' ? 'speaker' : 'text'};
    if (kind === block.kind) {setFocus(destination); return;}
    change({...current, blocks: blocks.map(b => b.id === block.id ? {...b, kind, speaker: ''} : b)}, destination, true);
  }
  function join(id: string) {
    try {
      const index = scene.blocks.findIndex(b => b.id === id), previous = scene.blocks[index - 1];
      change(mergeScriptBlock(scene, id), {id: previous.id, field: 'text', position: previous.text.replace(/\r\n/g, '\n').length}, true);
    } catch (caught) {if (!(caught instanceof ScriptEditError)) throw caught; setError(caught);}
  }
  function key(event: KeyboardEvent<HTMLTextAreaElement>, b: ScriptBlock) {
    if (isComposingKey(event)) return;
    const {selectionStart: start, selectionEnd: end} = event.currentTarget;
    if (event.key === 'Enter' && !event.shiftKey && !event.ctrlKey && !event.metaKey && !event.altKey) {
      event.preventDefault(); const id = crypto.randomUUID();
      change(splitScriptBlock(current, b.id, start, end, id), {id, field: 'text', position: 0}, true);
    } else if (event.key === 'Backspace' && !event.ctrlKey && !event.metaKey && !event.altKey && start === 0 && end === 0 && blocks[0].id !== b.id) {
      event.preventDefault(); join(b.id);
    }
  }
  function append(kind: ScriptBlock['kind']) {
    const id = crypto.randomUUID();
    change({...scene, blocks: [...scene.blocks, {id, kind, text:'', speaker:''}]},
      {id, field:kind==='dialogue'?'speaker':'text'}, true);
  }
  function move(id: string, by: number) {
    const next = [...scene.blocks], index = next.findIndex(b => b.id === id);
    [next[index], next[index + by]] = [next[index + by], next[index]];
    change({...scene, blocks: next}, {id, field: 'text'}, true);
  }
  function remove(index: number) {
    const next = scene.blocks.filter((_, i) => i !== index);
    change({...scene, blocks: next}, {id: next[index]?.id ?? next[index - 1]?.id ?? placeholderId, field: 'text'}, true);
  }

  return <div ref={host} className="screenplay-scene continuous-scene" aria-label={writerText("Editor liền mạch")}>
    <label>{writerText("Tiêu đề cảnh")}<input className="script-heading-input" maxLength={500} value={scene.heading} onChange={e => change({...scene, heading: e.target.value})}/></label>
    <div className="continuous-toolbar">
      <label htmlFor={`${prefix}-format`}>{writerText("Đang viết")}</label>
      <select id={`${prefix}-format`} value={part} onChange={e => convert(e.target.value as Part)}>
        <option value="action">{writerText("Hành động")}</option><option value="character">{writerText("Nhân vật")}</option><option value="dialogue">{writerText("Lời thoại")}</option>
      </select>
      <SceneHint title={writerText("Cách viết")}>{writerText("Enter sang đoạn hành động tiếp. Chọn Nhân vật, gõ tên rồi Enter để viết lời thoại. Shift+Enter xuống dòng trong cùng đoạn. Tab chuyển focus. Dán văn bản giữ các xuống dòng trong đoạn, không tự đoán người nói. Chuyển cảnh giữ phần đang viết; lưu kịch bản để mở lại lần sau. Không cần thoại để lưu nháp.")}</SceneHint>
    </div>
    {error && <p role="alert">{writerText(error.issue)}</p>}
    <div className="continuous-page">
      {blocks.map((b, index) => <div key={b.id} className={`continuous-block${b.kind==='dialogue'?' script-dialogue':''}`} data-script-block={b.id} data-cited={hasFeedback?.(b.id)}>
        {hasFeedback?.(b.id) && <button type="button" className="citation" onClick={event=>onFeedback?.(event.currentTarget,b.id)}>
          {writerText("Góp ý đoạn")} {index+1}
        </button>}
        {b.kind === 'dialogue' && <>
          <label className="sr-only" htmlFor={`${prefix}-${b.id}-speaker`}>{writerText("Người nói đoạn")} {index + 1}</label>
          <input id={`${prefix}-${b.id}-speaker`} className="script-speaker-input" data-script-field="speaker" maxLength={200} placeholder={writerText("Tên nhân vật")} value={b.speaker}
            onFocus={() => setActive({id: b.id, part: 'character'})} onChange={e => edit(b.id, 'speaker', e.target.value)}
            onKeyDown={e => {if (e.key === 'Enter' && !isComposingKey(e)) {e.preventDefault(); setActive({id: b.id, part: 'dialogue'}); setFocus({id: b.id, field: 'text', position: 0});}}}/>
        </>}
        <label className="sr-only" htmlFor={`${prefix}-${b.id}-text`}>{b.kind === 'action' ? writerText("Hành động") : writerText("Lời thoại")} {writerText("đoạn")} {index + 1}</label>
        <textarea id={`${prefix}-${b.id}-text`} className="script-copy-input" data-script-field="text" rows={3} maxLength={10000} value={b.text}
          placeholder={b.kind === 'action' ? writerText("Viết điều người xem nhìn hoặc nghe thấy…") : writerText("Nhân vật nói gì?")}
          onFocus={() => setActive({id: b.id, part: b.kind})} onChange={e => edit(b.id, 'text', e.target.value)} onKeyDown={e => key(e, b)}/>
        {scene.blocks.length > 0 && <details className="continuous-block-menu"><summary>{writerText("Thao tác đoạn")} {index + 1}</summary>
          <button type="button" disabled={index === 0} onClick={() => move(b.id, -1)}>{writerText("Đưa khối lên")}</button>
          <button type="button" disabled={index === blocks.length - 1} onClick={() => move(b.id, 1)}>{writerText("Đưa khối xuống")}</button>
          <button type="button" disabled={index === 0} onClick={() => join(b.id)}>{writerText("Gộp với đoạn trước")}</button>
          <button type="button" onClick={() => remove(index)}>{writerText("Xóa khối")}</button>
        </details>}
      </div>)}
    </div>
    <div className="writing-insert">
      <button type="button" className="secondary" onClick={()=>append('action')}><span aria-hidden="true">＋</span> {writerText("Thêm hành động")}</button>
      <button type="button" className="secondary" onClick={()=>append('dialogue')}><span aria-hidden="true">＋</span> {writerText("Thêm lời thoại")}</button>
    </div>
    {redo && redo.scope === scope && sceneKey(scene) === redo.after &&
      <button type="button" onClick={()=>change(redo.before, undefined, true)}>{writerText("Làm lại thao tác đoạn")}</button>}
    {undo && undo.scope === scope && sceneKey(scene) === undo.after && <button type="button" onClick={() => {
      setRedo({before:scene, after:sceneKey(undo.before), scope});
      onChange(undo.before); setUndo(null); setError(null);
    }}>{writerText("Hoàn tác thao tác đoạn")}</button>}
  </div>;
}
