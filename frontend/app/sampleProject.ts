import type { ScriptBlock } from "./screenplayTypes";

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
