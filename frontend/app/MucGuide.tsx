import { useLayoutEffect, useState } from "react";
import { MucIcon } from "./MucTrial";

type Box = Pick<DOMRect, "left" | "top" | "width" | "height">;
type Point = { x: number; y: number };
type Cue = Point & { side: string };
const size = 46, gap = 10;

export function beside(box: Box, obstacles: Box[]) {
  const view = window.visualViewport;
  const x = view?.offsetLeft ?? 0, y = view?.offsetTop ?? 0;
  const right = x + (view?.width ?? innerWidth), bottom = y + (view?.height ?? innerHeight);
  const l = box.left, t = box.top, r = l + box.width, b = t + box.height;
  if (l < x-6 || t < y-6 || r > right+6 || b > bottom+6) return;
  // Prefer the trailing edge of wide fields, away from the start of the text.
  const candidates: Cue[] = [];
  for (const fraction of [1, 0, .5]) {
    const row = t + (box.height-size)*fraction;
    const column = l + (box.width-size)*fraction;
    candidates.push(
      { x:r+gap, y:row, side:"right" }, { x:l-size-gap, y:row, side:"left" },
      { x:column, y:b+gap, side:"below" }, { x:column, y:t-size-gap, side:"above" },
    );
  }
  return candidates.find(p => p.x >= x+6 && p.y >= y+6 && p.x+size <= right-6 && p.y+size <= bottom-6
    && obstacles.every(o => p.x >= o.left+o.width+4 || p.y >= o.top+o.height+4
      || p.x+size+4 <= o.left || p.y+size+4 <= o.top));
}

export function MucGuide({ at, home }: { at: Cue; home: Point | null }) {
  return <span className="muc-guide" aria-hidden="true" data-side={at.side} style={{
    width:size, height:size, left:at.x, top:at.y,
    ...home && { "--muc-x":home.x+"px", "--muc-y":home.y+"px" },
  }}><MucIcon /></span>;
}

// Only a confirmed focus handoff from FirstFrame may start a live indication.
export function MucFocus({ node, home, clear }: { node: HTMLElement; home: Point | null; clear: () => void }) {
  const [mark, setMark] = useState<{ box: Box; at?: Cue }>();
  useLayoutEffect(() => {
    let frame = 0;
    const view = window.visualViewport;
    function measure() {
      if (!node.isConnected || document.activeElement !== node || node.matches(":disabled")
        || node.closest("[hidden],[inert]") || !node.getClientRects().length) return clear();
      const r = node.getBoundingClientRect();
      const center = document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
      if (!center || !node.contains(center)) return setMark(undefined);
      const box = { left:r.left-5, top:r.top-5, width:r.width+10, height:r.height+10 };
      const blocked = [...document.querySelectorAll(".tour-notice, .save-toolbar, #workspace-guide")]
        .filter(el => el.getClientRects().length).map(el => el.getBoundingClientRect());
      setMark({ box, at:beside(box,blocked) });
    }
    function schedule() { cancelAnimationFrame(frame); frame = requestAnimationFrame(measure); }
    const resize = new ResizeObserver(schedule);
    resize.observe(node);
    resize.observe(document.body);
    const changes = new MutationObserver(schedule);
    changes.observe(document.querySelector(".workspace") ?? document.body, {
      subtree:true, childList:true, attributes:true, attributeFilter:["hidden","disabled","open","inert","class"],
    });
    node.addEventListener("blur",clear);
    node.addEventListener("input",clear);
    window.addEventListener("resize",schedule);
    window.addEventListener("scroll",schedule,true);
    view?.addEventListener("resize",schedule);
    view?.addEventListener("scroll",schedule);
    measure();
    return () => {
      cancelAnimationFrame(frame);
      resize.disconnect();
      changes.disconnect();
      node.removeEventListener("blur",clear);
      node.removeEventListener("input",clear);
      window.removeEventListener("resize",schedule);
      window.removeEventListener("scroll",schedule,true);
      view?.removeEventListener("resize",schedule);
      view?.removeEventListener("scroll",schedule);
    };
  }, [node,clear]);
  return mark && <>
    <span className="muc-ring" aria-hidden="true" style={mark.box}/>
    {mark.at && <MucGuide at={mark.at} home={home}/>}
  </>;
}
