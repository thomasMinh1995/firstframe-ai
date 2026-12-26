// QA only. One monotonic clock per attempt. Never retain a project, identifier or text.
type Kind = "plan" | "feedback" | "writing" | "draft";
type Outcome = "success" | "error" | "cancelled" | "left" | "partial" | "needs_input";
type Sample = {
  stopAt?: number; stopMs?: number;
  kind: Kind; start: number; first: number | null; available: number | null;
  readable: number | null; total: number | null; token: null; outcome: Outcome | null; hidden: boolean;
};

export function measurement(kind: Kind, now = () => performance.now()) {
  const row: Sample = {kind, start:now(), first:null, available:null, readable:null,
    total:null, token:null, outcome:null, hidden:false};
  const elapsed = () => now() - row.start;
  return {
    row,
    event(type: "heartbeat" | "progress" | "checkpoint" | "preview" | "result") {
      if (row.outcome || type === "heartbeat") return;
      row.first ??= elapsed();
      if (type === "checkpoint" || type === "preview" || type === "result") row.available ??= elapsed();
    },
    stop() { if (!row.outcome) row.stopAt ??= elapsed(); },
    hide() { row.hidden = true; },
    readable() {
      if (!row.hidden && row.available !== null && (!row.outcome || row.outcome === "success"))
        row.readable ??= elapsed();
    },
    end(outcome: Outcome) {
      if (row.outcome) return;
      row.outcome = outcome;
      row.total = elapsed();
      if (outcome === "cancelled" && row.stopAt !== undefined) row.stopMs = row.total - row.stopAt;
    },
  };
}

// The staging build and this tab must both opt in. No storage or telemetry.
function stagingDiagnostics() {
  return process.env.NEXT_PUBLIC_STAGING_STREAM_METRICS === "true" && typeof window !== "undefined"
    && window.location.origin === process.env.NEXT_PUBLIC_API_BASE_URL
    && new URLSearchParams(window.location.search).get("streamQA") === "1";
}

type Marker = "meta" | "first-block" | "revoked" | "draft-state" | "recovery-state" | "recovery-snapshot" | "cancelled";
export function streamDiagnostic(marker: Marker) {
  if (stagingDiagnostics()) console.info("[streamQA]", marker);
}

export function beginMeasurement(kind: Kind) {
  if (typeof window === "undefined") return;
  const diagnostic = stagingDiagnostics();
  let m: ReturnType<typeof measurement>;
  try {
    if (diagnostic) {
      m = measurement(kind);
    } else {
      if (!["localhost","127.0.0.1"].includes(window.location.hostname)) return;
      const samples = (window as Window & {__ffStreamMetrics?: Sample[]}).__ffStreamMetrics;
      if (!Array.isArray(samples)) return;
      m = measurement(kind);
      samples.push(m.row);
    }
  } catch { return; }
  function report() {
    if (!diagnostic) return;
    const {first,available,readable,total,stopMs,outcome,hidden} = m.row;
    console.info("[streamQA]", JSON.stringify({kind,first,available,readable,total,stopMs,outcome,hidden}));
  }
  let frame = 0;
  function visibility() { if (document.hidden) m.hide(); }
  visibility();
  document.addEventListener("visibilitychange",visibility);
  function stop() {
    cancelAnimationFrame(frame);
    frame = 0;
    document.removeEventListener("visibilitychange",visibility);
  }
  return {
    kind, event:m.event, stop:m.stop,
    watch(selector: string) {
      if (frame || m.row.outcome || m.row.hidden || m.row.readable !== null) return;
      // Wait for the actual reader, including content behind a folded assistant.
      const check = () => {
        if (m.row.hidden || performance.now()-m.row.start > 120000) { stop(); return; }
        const element = document.querySelector<HTMLElement>(selector);
        const box = element?.getBoundingClientRect();
        if (element && box && box.width && box.height && box.top < innerHeight && box.bottom > 0 &&
            (!element.checkVisibility || element.checkVisibility({visibilityProperty:true, opacityProperty:true}))) {
          m.readable();
          report();
          frame = 0;
          if (m.row.outcome) stop();
        } else frame = requestAnimationFrame(check);
      };
      frame = requestAnimationFrame(check);
    },
    end(outcome: Outcome) {
      m.end(outcome);
      report();
      if (outcome !== "success" || !frame) stop();
    },
  };
}
