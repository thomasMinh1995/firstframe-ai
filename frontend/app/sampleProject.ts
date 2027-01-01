import type { ScriptBlock, ScriptScene } from "./screenplayTypes";

export const sampleTitle = "Vải đầu mùa";
export const sampleSummary = "Chỉ vì một lời nhắc của mẹ, Huy kiên nhẫn đưa hai túi vải đầu mùa về nhà.";

export const sampleIdea = "Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua, nhưng mua nhiều quá. Hai túi vải cứ nghiêng sang hai bên. Cậu dừng lại, buộc lại, rồi kiên nhẫn đưa món quà về nhà.";
export const sampleOutline = [
  { id: "scene-1", heading: "01 · NHÀ · SÁNG", text: "Mẹ nhắc đến vải đầu mùa. Huy nghe thấy và lấy xe đi chợ." },
  { id: "scene-2", heading: "02 · CHỢ · SÁNG", text: "Huy lựa vải, ngập ngừng rồi lấy thêm. Hai túi đầy treo hai bên ghi đông." },
  { id: "scene-3", heading: "03 · ĐƯỜNG VỀ · TRƯA", text: "Xe chao đảo. Huy dừng, buộc lại túi, thử đi rồi quyết định dắt xe." },
  { id: "scene-4", heading: "04 · NHÀ · TRƯA", text: "Huy đặt vải lên bàn. Mẹ bật cười, kéo ghế cho cậu ngồi." },
];

export const sampleSceneHeading = "1. NỘI. BẾP NHÀ HUY — SÁNG";
export const sampleSceneBlocks: ScriptBlock[] = [
  { id: "sample-1", kind: "action", speaker: "", text: "Mẹ rửa chiếc rổ dưới vòi nước. Huy ngồi ở bàn, xỏ lại dây giày." },
  { id: "sample-2", kind: "dialogue", speaker: "MẸ", text: "Đến mùa vải rồi nhỉ." },
  { id: "sample-3", kind: "action", speaker: "", text: "Huy ngẩng lên. Mẹ vẫn cúi rửa rổ." },
  { id: "sample-4", kind: "action", speaker: "", text: "Cậu lấy chiếc nón treo ở cửa. Ngoài sân, chân chống xe đạp bật lên một tiếng khô." },
];

// The README demo saves a different scene from the opening scene shown at /sample.
const demoDialogue = "Ngồi xuống ăn với mẹ đi.";
export const landingExample = {
  idea: "Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua. Hai túi vải kéo lệch ghi đông nên cậu dắt xe về. Mẹ kéo ghế cho Huy ngồi cạnh.",
  question: "Bạn muốn người xem nhận ra Huy quan tâm đến mẹ qua hành động nào?",
  before: "Mẹ cảm ơn con đã đi mua vải.",
  after: demoDialogue,
  sceneHeading: "1. NỘI. BẾP NHÀ HUY – TRƯA",
  sceneBlocks: [
    { id: "demo-action", kind: "action", speaker: "", text: "Huy đặt hai túi vải lên bàn. Quai túi hằn trên tay cậu. Mẹ kéo ghế bên cạnh mình." },
    { id: "demo-dialogue", kind: "dialogue", speaker: "MẸ", text: demoDialogue },
  ] satisfies ScriptBlock[],
};

// Both the sample reader and the offline PDF generator consume these same blocks.
export type SampleLine = "before" | "after";
export function sampleScreenplay(line: SampleLine): ScriptScene[] {
  const scenes: {heading: string; blocks: ScriptBlock[]}[] = [
    {heading: sampleSceneHeading.replace(/^1\. /, ""), blocks: sampleSceneBlocks},
    {heading: "NGOẠI. SẠP HOA QUẢ — SÁNG", blocks: [
      {id:"market-pick", kind:"action", speaker:"", text:"Huy nhấc một chùm vải lên, xoay trong tay. Người bán mở túi."},
      {id:"market-ask", kind:"dialogue", speaker:"NGƯỜI BÁN", text:"Thế này nhé?"},
      {id:"market-more", kind:"action", speaker:"", text:"Huy nhìn chiếc túi rồi chỉ thêm một chùm. Cậu móc hai túi vải nặng trĩu lên ghi đông."},
    ]},
    {heading: "NGOẠI. ĐƯỜNG VỀ NHÀ — TRƯA", blocks: [
      {id:"road-stop", kind:"action", speaker:"", text:"Bánh trước lượn sang trái. Một túi vải đập nhẹ vào khung xe. Huy bóp phanh."},
      {id:"road-walk", kind:"action", speaker:"", text:"Huy buộc lại quai túi. Đi được vài mét, xe lại nghiêng. Cậu xuống yên, chậm rãi dắt xe đi."},
    ]},
    {heading: landingExample.sceneHeading.replace(/^1\. /, ""), blocks: [
      landingExample.sceneBlocks[0], {...landingExample.sceneBlocks[1], text:landingExample[line]},
    ]},
  ];
  return scenes.map((scene,i) => ({...scene,id:"sample-script-"+(i+1),source_scene_id:sampleOutline[i].id}));
}
