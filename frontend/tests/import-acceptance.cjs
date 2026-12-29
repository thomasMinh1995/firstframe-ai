const assert=require("node:assert/strict");
const {startReview,change,assemble,preview,confirm}=require(process.argv[2]+"/screenplayImport/review.js");
const {randomUUID}=require("node:crypto");
// Fixed labels, revision 1. Dialogue labels include speaker and the inclusive text span.
// Ambiguous fixtures specify blocking lines and the author's intended resolution.
const keep={accept:true}, action={role:"action"};
const dev=[
 ["vi","text","NỘI. BẾP\n\nMẸ\nĂn đi.\nCơm còn nóng.\n\nNGOẠI. HÈ\nMưa rơi.",[1,7],["MẸ/4-5"]],
 ["vi","text","NGOẠI. DỐC\nGió thổi.\n\nAN\nChờ đã.\n\nAN\nCó ai không?",[1],["AN/5-5","AN/8-8"]],
 ["vi","fountain",".Phòng thu\n!Cánh cửa bật mở.\n@Minh\nThử tiếng.",[1],["Minh/4-4"]],
 ["vi","fountain","NỘI. KHO\n@Thảo\nĐèn đâu?\n\n.Bên ngoài\n!Im lặng.",[1,5],["Thảo/3-3"]],
 ["en","text","INT. CABIN\nLight filters in.\n\nELLIS\nHello?\n\nEXT. FIELD\nWind.",[1,7],["ELLIS/5-5"]],
 ["en","text","I/E. BUS\nLEE\nThanks.\nSee you.\n\nLEE\nWait!",[1],["LEE/3-4","LEE/7-7"]],
 ["en","fountain",".Rooftop\n!A light blinks.\n@Jess\nNow?",[1],["Jess/4-4"]],
 ["en","fountain","EXT. TRACK\n@Ty\nGo.\n\n.Pit\n!Silence.",[1,5],["Ty/3-3"]],
 ["vi","amb","Mẹ dừng lại.",[],[],{1:{heading:"NỘI. PHÒNG"}}],
 ["vi","amb","NỘI. BẾP\nMẸ: Ăn đi.",[],[],{2:keep}],
 ["en","amb","INT. HOUSE\n\nDOOR OPENS\nA cat darts in.",[],[],{3:action,4:action}],
 ["en","amb","## Notes\nINT. LAB\nLights flicker.",[],[],{1:{role:"source",accept:true}}],
];
const held=[
 ["vi","text","\ufeffNGOẠI. ĐÊM\r\n  Lửa cháy. 🔥\r\n\r\nBÌNH\r\nVề thôi.\r\n\r\nNỘI. XE\r\nGhế trống.",[1,7],["BÌNH/5-5"]],
 ["vi","text","NỘI/NGOẠI. BẾN\nLAN\nVé của anh.\nGiữ nhé.\n\nPHÚ\nCảm ơn.",[1],["LAN/3-4","PHÚ/7-7"]],
 ["vi","fountain",".Mái hiên\n@Bà Tư\nĐợi chút.\n!Bà khép cửa.\n.Sân\n!Trời tối.",[1,5],["Bà Tư/3-3"]],
 ["vi","fountain","NỘI. PHỐ\n!PHỐ\n@Phố\nTôi đây.\nGọi tôi à?",[1],["Phố/4-5"]],
 ["en","text","INT./EXT. CAR\n\nMAX\nI know.\n\nEXT. BAY\nMAX\nStill here.",[1,6],["MAX/4-4","MAX/8-8"]],
 ["en","text","EXT. RIVER\rJUNE\rCold.\rVery cold.",[1],["JUNE/3-4"]],
 ["en","fountain",".Lower deck\n!WAVES\n@Jean-Luc\nHold tight.\n.Upper deck\n!Spray.",[1,5],["Jean-Luc/4-4"]],
 ["en","fountain","INT. RADIO\n@Sam (V.O.)\nStill awake?\n\n@Kim\nBarely.",[1],["Sam (V.O.)/3-3","Kim/6-6"]],
 ["vi","amb","NỘI. XE\n\n(tiếng nhỏ)\nChưa đến sao?",[],[],{3:action,4:{role:"dialogue",speaker:"An"}}],
 ["vi","amb","NỘI. SẢNH\n\nĐÈN TẮT\nKhách quay đi.",[],[],{3:action,4:action}],
 ["en","amb","INT. ROOM\n[[do not print]]\nA box.",[],[],{2:{role:"source",accept:true}},"fountain"],
 ["en","amb","EXT. HILL\n\nJO ^\nUp there.",[],[],{3:action,4:{role:"dialogue",speaker:"Jo"}},"fountain"],
];
function score(actual,expected,c) {
  const matches=actual.filter(item=>expected.includes(item)).length;
  c[0]+=matches;c[1]+=actual.length-matches;c[2]+=expected.length-matches;
}
const accepted=[];
for(const [group,items] of Object.entries({dev,held})) for(const lang of ["vi","en"]) {
  const scene=[0,0,0],speech=[0,0,0];
  let lines=0,checks=0,turns=0,scenes=0,corrections=0;
  const cases=items.filter(row=>row[0]===lang);
  assert.equal(cases.length,6);
  for(const [language,kind,text,starts,spans,edits,format] of cases) {
    let state=startReview(text,format??(kind==="amb"?"text":kind),"Sample",language);
    const parsed=assemble(state);
    if(edits) {
      assert.equal(preview(state).ready,undefined);
      assert.ok(parsed.errors.some(e=>e.line===Number(Object.keys(edits)[0])));
      for(const [from,edit] of Object.entries(edits)){
        state=change(state,Number(from),edit);
        if(edit.speaker) state=change(state,Number(from),{speaker:edit.speaker});
        if(edit.role==="source") {
          assert.equal(preview(state).ready,undefined);
          state=change(state,Number(from),keep);
        }
      }
      checks++;
    } else {
      const dialogues=parsed.payload.segments.filter(r=>r.role==="dialogue" || r.role==="inline_dialogue")
        .map(r=>parsed.payload.reviewed.scenes[r.scene].blocks[r.block].speaker+"/"+r.from+"-"+r.to);
      score(parsed.starts,starts,scene);
      score(dialogues,spans,speech);
      corrections+=parsed.errors.length;
    }
    const request=confirm(preview(state),randomUUID());
    assert.ok(request,JSON.stringify(assemble(state).errors));
    assert.equal(request.raw_text,text);
    let cursor=1;
    for(const r of request.segments){assert.equal(r.from,cursor);assert.ok(r.to>=r.from);cursor=r.to+1;}
    assert.equal(cursor,state.lines.length+1);
    lines+=state.lines.length;
    scenes+=request.reviewed.scenes.length;
    turns+=request.reviewed.scenes.flatMap(s=>s.blocks).filter(b=>b.kind==="dialogue").length;
    accepted.push(request);
  }
  for(const [tp,fp,fn] of [scene,speech]) assert.ok(2*tp/(2*tp+fp+fn)>=.95);
  assert.equal(checks,2);
  console.log("import-v1",{group,lang,lines,scenes,turns,scene,speech,checks,corrections});
}
if(process.argv[3]) require("node:fs").writeFileSync(process.argv[3],JSON.stringify(accepted));
