import { landingExample, sampleIdea, sampleOutline, sampleSceneBlocks, sampleSceneHeading } from "./sampleProject";

export const landingCopy = {
  "Trang giới thiệu": "About FirstFrame",
  "Vải đầu mùa": "First Lychees",
  "Kịch bản mẫu": "Sample screenplay",
  "Đăng nhập": "Sign in",
  "Không gian viết": "Writing workspace",
  "FirstFrame giúp người mới viết phim ngắn bắt đầu từ điều họ thấy, nghe hoặc nhớ.": "FirstFrame helps new writers turn something they saw, heard or remember into a short film.",
  "Bắt đầu viết": "Start writing",
  "Xem một ví dụ": "See an example",
  "Huy dắt xe đạp chở hai túi vải qua cánh đồng.": "Huy walks his bicycle across a field with two bags of lychees on the handlebars.",
  "Ngoại · Đường về nhà": "Ext. · The way home",
  "Nội · Bếp nhà Huy": "Int. · Huy’s kitchen",
  "Đọc trích đoạn": "Read excerpt",
  "Xem tranh": "View illustration",
  "Đọc cảnh đã lưu": "Read the saved scene",
  "FirstFrame đưa ra gợi ý. Bạn quyết định giữ gì, sửa gì và chọn bản nào để xuất PDF.": "FirstFrame offers suggestions. You decide what to keep, what to revise and which version to export as a PDF.",
  "Kịch bản Vải đầu mùa": "First Lychees screenplay",
  "Khoảnh khắc ban đầu": "The moment that started it",
  "Câu hỏi gợi mở minh họa": "A question to explore",
  "Trong demo, ý tưởng đã đủ rõ để viết tiếp. Đây là một câu hỏi có thể dùng khi muốn làm rõ thêm.": "This idea is already clear enough to write. Here’s one question you could ask to explore it further.",
  "Sửa lời thoại của mẹ": "Revising the mother’s line",
  "Trước khi sửa": "First draft",
  "Sau khi sửa": "Revision",
  "Về không gian viết": "Back to the workspace",
  "Một dự án mẫu từ ý tưởng đến kịch bản.": "A sample project from idea to screenplay.",
  "Ý tưởng": "Story idea",
  "Dàn cảnh": "Scene outline"
} as const;

const sample = { sampleIdea, sampleOutline, sampleSceneBlocks, sampleSceneHeading, landingExample };
export const examples: Record<"vi" | "en", typeof sample> = {
  vi: sample,
  en: {
    sampleIdea: "Huy’s mother mentions a craving for the season’s first lychees. He cycles to the market but buys too many. The bags keep tipping sideways. He stops, ties them back on and patiently brings her gift home.",
    sampleOutline: [
      {id:"scene-1",heading:"01 · HOME · MORNING",text:"His mother mentions the first lychees of the season. Huy hears her and takes his bike to the market."},
      {id:"scene-2",heading:"02 · MARKET · MORNING",text:"Huy picks out lychees, hesitates and adds more. A full bag hangs from each handlebar."},
      {id:"scene-3",heading:"03 · ROAD HOME · NOON",text:"The bicycle wobbles. Huy stops, reties the bags and tries riding again before deciding to walk."},
      {id:"scene-4",heading:"04 · HOME · NOON",text:"Huy sets the lychees on the table. His mother laughs and pulls up a chair for him."},
    ],
    sampleSceneHeading: "1. INT. HUY’S KITCHEN — MORNING",
    sampleSceneBlocks: [
      {id:"sample-1",kind:"action",speaker:"",text:"Mother rinses a basket under the tap. Huy sits at the table, retying his shoelaces."},
      {id:"sample-2",kind:"dialogue",speaker:"MOTHER",text:"It’s lychee season already, isn’t it?"},
      {id:"sample-3",kind:"action",speaker:"",text:"Huy looks up. His mother is still bent over the basket."},
      {id:"sample-4",kind:"action",speaker:"",text:"He takes his hat from the door. Outside, a bicycle kickstand snaps up."},
    ],
    landingExample: {
      idea: "Huy’s mother craves the season’s first lychees. He cycles to the market. The bags pull his handlebars sideways, so he walks the bike home. His mother pulls up a chair for him beside her.",
      question: "What could Huy do to show the audience how much he cares for his mother?",
      before: "Thank you for getting the lychees for me.",
      after: "Sit down and have some with me.",
      sceneHeading: "1. INT. HUY’S KITCHEN — NOON",
      sceneBlocks: [
        {id:"demo-action",kind:"action",speaker:"",text:"Huy sets two bags of lychees on the table. The handles have left marks on his hands. His mother pulls up a chair beside her."},
        {id:"demo-dialogue",kind:"dialogue",speaker:"MOTHER",text:"Sit down and have some with me."},
      ],
    },
  },
};
