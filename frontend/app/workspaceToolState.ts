import { navigationCopy } from "./navigationCopy";
import { labelsFor } from "./labels";
import type {UiLanguage} from "./language";
import type {Project} from './projectsApi';
import type {OperationKind} from './progressState';

export const workspaceStepLabels = {
  idea: 'Chất liệu',
  choices: 'Làm rõ',
  draft: 'Story plan',
  outline: 'Dàn cảnh',
  script: 'Viết & sửa',
  export: 'Đọc & xuất',
} as const;

export function stepsFor(language: UiLanguage) {
  return language === "vi" ? workspaceStepLabels : {
    idea:"Story idea", choices:"Clarify", draft:"Story plan", outline:"Scene outline",
    script:"Write & revise", export:"Read & export",
  };
}

export function storyPlanActionLabel(hasDraft: boolean, language: UiLanguage = "vi") {
  if (language === "en") return hasDraft ? "Propose a new story plan" : "Create story plan";
  return hasDraft ? 'Tạo đề xuất khung truyện' : 'Tạo khung truyện';
}

export type WorkspaceTool = 'moment'|'clarify'|'limits'|'plan'|'outline'|'write'|'review'|'history'|'reader'|'selection'|'pdf';
export type WorkspaceToolSelection = { tool: WorkspaceTool; opener: HTMLElement };
export const toolOperations: Partial<Record<WorkspaceTool, OperationKind[]>> = {
  plan:['plan'], outline:['scene-suggestions','scene-sketches'],
  write:['screenplay-proposals'], review:['review','screenplay-reviews'],
};
export function workspaceGroup(stage:string) {
  return ['workspace-idea','workspace-choices'].includes(stage)?'idea':stage==='workspace-export'?'finish':'draft';
}
export function workspaceJourney(project:Project|null, briefChanged:boolean, language: UiLanguage = "vi") {
  const workspaceStepLabels = stepsFor(language);
  return [
    {id:'workspace-idea',label:workspaceStepLabels.idea,available:!!project},
    {id:'workspace-choices',label:workspaceStepLabels.choices,available:!!project?.analysis&&!briefChanged},
    {id:'workspace-draft',label:workspaceStepLabels.draft,available:!!project?.draft||!!project?.plan_generations?.length},
    {id:'workspace-outline',label:workspaceStepLabels.outline,available:!!project?.draft||!!project?.scene_outline},
    {id:'workspace-script',label:workspaceStepLabels.script,available:!!project?.scene_outline||!!project?.screenplay},
    {id:'workspace-export',label:workspaceStepLabels.export,available:!!project?.screenplay},
  ];
}
export function writingStep(hasDraft: boolean, hasOutline: boolean, hasScript: boolean) {
  if (hasScript) return "script";
  if (hasOutline) return "outline";
  if (hasDraft) return "draft";
  return null;
}

export function clarificationLabel(project: Project, language: UiLanguage) {
  const tr = labelsFor(navigationCopy, language);
  return project.analysis?.missing_information?.length === 0
    ? tr("Xem lại phần Làm rõ") : tr("Xem các lựa chọn ở {0}", stepsFor(language).choices);
}

export function workspaceNextStep(stage:string, project:Project, briefChanged:boolean, blockingRun:boolean, language: UiLanguage = "vi") {
  const workspaceStepLabels = stepsFor(language);
  const tr = labelsFor(navigationCopy, language);
  const noQuestions=project.analysis?.missing_information?.length===0;
  if(stage==='workspace-idea') {
    const resume = writingStep(!!project.draft, !!project.scene_outline, !!project.screenplay);
    if (resume) return {
      label: tr("Tiếp tục ở {0}", workspaceStepLabels[resume]), target: `workspace-${resume}`,
      hint: briefChanged ? tr("Ý tưởng đã thay đổi. Kiểm tra nguồn khi viết tiếp.") : tr("Bạn có thể viết tiếp. Làm rõ là tùy chọn."),
    };
    if(blockingRun)return {label:tr("Mở lượt tự động đang có"),target:'draft-run'};
    if(!project.analysis||briefChanged)return {label:tr("Cùng làm rõ chất liệu"),target:'analyze'};
    return {label:clarificationLabel(project,language),target:'workspace-choices'};
  }
  if(stage==='workspace-choices') {
    if(!project.analysis||briefChanged) return {label:tr("Về Chất liệu"),target:'workspace-idea',
      hint:tr("Xem lại chất liệu trước khi làm rõ.")};
    if(project.draft) return {label:tr("Đọc {0} đang có", workspaceStepLabels.draft),target:'workspace-draft',
      hint:tr("Bạn có thể đọc lại bản đã tạo hoặc tạo đề xuất mới.")};
    if(noQuestions) return {
      label:tr("Đến phần tạo khung truyện"),target:'clarification-complete',
      hint:tr("Ý tưởng đã đủ rõ để tạo khung truyện.")};
    return {label:tr("Xem lựa chọn trước khi tạo khung truyện"),target:'clarification-complete',
      hint:tr("Trả lời hoặc để mở câu hỏi trước khi tạo khung truyện.")};
  }
  if(stage==='workspace-draft')return project.draft
    ?{label:tr("Sang {0}", workspaceStepLabels.outline),target:'workspace-outline'}
    :{label:tr("Xem đề xuất đã lưu"),target:'workspace-draft'};
  if(stage==='workspace-outline')return project.scene_outline||project.screenplay
    ?{label:tr("Sang {0}", workspaceStepLabels.script),target:'workspace-script'}
    :{label:tr("Chọn nguồn để bắt đầu dàn cảnh"),target:'workspace-outline'};
  if(stage==='workspace-script')return project.screenplay
    ?{label:tr("{0} bản đã lưu", workspaceStepLabels.export),target:'workspace-export'}
    :{label:tr("Xem nguồn trước khi bắt đầu viết"),target:'workspace-script-start'};
  if(stage==='workspace-export')return {label:tr("Chọn bản đã đọc để xuất"),target:'workspace-export-choice'};
  return {label:tr("Về {0}", workspaceStepLabels.idea),target:'workspace-idea'};
}
export function workspaceFallbackStage(stage:string, briefChanged:boolean) {
  return briefChanged && stage === 'workspace-choices' ? 'workspace-idea' : stage;
}
export function workspaceToolSteps(tool:WorkspaceTool, saved:Project, dirty:boolean, language: UiLanguage = "vi") {
  const workspaceStepLabels = stepsFor(language);
  const tr = labelsFor(navigationCopy, language);
  const script=saved.screenplay;
  const written=script?.scenes.filter(s=>s.blocks.some(b=>b.text.trim())).length??0;
  const reviews=saved.screenplay_reviews?.length??0;
  const versions=(saved.screenplay_versions?.length??0)+(saved.scene_versions?.length??0)+saved.versions.length;
  const definitions:Partial<Record<WorkspaceTool,[string,boolean,string][]>>={
    plan:[[tr("Ý tưởng và lựa chọn nguồn"),!!saved.idea.trim(),tr("Nguồn đã lưu cùng dự án.")],[workspaceStepLabels.draft,!!saved.draft,tr("Mở bản hiện có để chỉnh; không tự tạo lại.")]],
    outline:[[tr("Nguồn Story plan"),!!saved.draft,tr("Giữ nguyên nguồn câu chuyện.")],[workspaceStepLabels.outline,!!saved.scene_outline,tr("{0} cảnh đã lưu.", saved.scene_outline?.scenes.length??0)],[tr("Nguồn để viết tiếp"),!!saved.scene_handoff,tr("Chỉ đổi nguồn khi bạn chủ động chọn.")]],
    write:[[tr("Nguồn dàn cảnh"),!!script,tr("Nguồn được giữ riêng cùng kịch bản.")],[tr("Nội dung các cảnh"),written>0,tr("{0}/{1} cảnh có nội dung đã lưu; chưa đánh giá chất lượng.", written, script?.scenes.length??0)]],
    review:[[tr("Bản thảo để đọc"),!!script||!!saved.draft,tr("Góp ý đọc đúng nguồn của từng lượt.")],[tr("Góp ý đã giữ"),reviews>0||!!saved.feedback,tr("{0} lượt góp ý cảnh đã lưu. Mở góp ý để đối chiếu nguồn trước khi dùng.", reviews)]],
    history:[[tr("Bản đang làm việc"),true,tr("Revision {0} đã xác nhận lưu.", saved.revision)],[tr("Các phiên bản trước"),versions>0,tr("{0} phiên bản được giữ để đọc và khôi phục.", versions)]],
  };
  return [...(definitions[tool]??[]).map(([label,available,detail])=>({label,status:available?'available' as const:'missing' as const,detail})),
    ...(dirty?[{label:tr("Thay đổi trên màn hình"),status:'unsaved' as const,detail:tr("Đang có sửa chưa xác nhận lưu; bản đã lưu vẫn được giữ.")}]:[])];
}
