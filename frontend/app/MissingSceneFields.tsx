import {useLabels} from "./UiLanguage";
import {outlineCopy} from "./outlineCopy";
import type {Scene} from "./sceneTypes";

export function MissingSceneFields({scenes, onFix}: {
  scenes: Scene[];
  onFix: (sceneId: string, field: "title" | "action", label: string) => void;
}) {
  const text = useLabels(outlineCopy);
  return scenes.map((scene, i) => (["title", "action"] as const).map(field => {
    if (scene[field].trim()) return null;
    const label = field === "title" ? text("Cảnh {0} · Bổ sung tên cảnh", i+1)
      : text("Cảnh {0} · Bổ sung diễn tiến", i+1);
    return <button type="button" className="secondary" key={scene.id+field}
      onClick={() => onFix(scene.id, field, label)}>{label}</button>;
  }));
}
