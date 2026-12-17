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

export function storyPlanActionLabel(hasDraft: boolean) {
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
export function workspaceJourney(project:Project|null, briefChanged:boolean) {
  return [
    {id:'workspace-idea',label:workspaceStepLabels.idea,available:!!project},
    {id:'workspace-choices',label:workspaceStepLabels.choices,available:!!project?.analysis&&!briefChanged},
    {id:'workspace-draft',label:workspaceStepLabels.draft,available:!!project?.draft||!!project?.plan_generations?.length},
    {id:'workspace-outline',label:workspaceStepLabels.outline,available:!!project?.draft||!!project?.scene_outline},
    {id:'workspace-script',label:workspaceStepLabels.script,available:!!project?.scene_outline||!!project?.screenplay},
    {id:'workspace-export',label:workspaceStepLabels.export,available:!!project?.screenplay},
  ];
}
export function workspaceNextStep(stage:string, project:Project, briefChanged:boolean, blockingRun:boolean) {
  const noQuestions=project.analysis?.missing_information?.length===0;
  if(stage==='workspace-idea') {
    if(blockingRun)return {label:'Mở lượt tự động đang có',target:'draft-run'};
    if(!project.analysis||briefChanged)return {label:'Cùng làm rõ chất liệu',target:'analyze'};
    const label=noQuestions?'Xem lại phần Làm rõ':`Xem các lựa chọn ở ${workspaceStepLabels.choices}`;
    return {label,target:'workspace-choices'};
  }
  if(stage==='workspace-choices') {
    if(!project.analysis||briefChanged) return {label:'Về Chất liệu',target:'workspace-idea',
      hint:'Xem lại chất liệu trước khi làm rõ.'};
    if(project.draft) return {label:`Đọc ${workspaceStepLabels.draft} đang có`,target:'workspace-draft',
      hint:'Bạn có thể đọc lại bản đã tạo hoặc tạo đề xuất mới.'};
    if(noQuestions) return {
      label:'Đến phần tạo khung truyện',target:'clarification-complete',
      hint:'Ý tưởng đã đủ rõ để tạo khung truyện.'};
    return {label:'Xem lựa chọn trước khi tạo khung truyện',target:'clarification-complete',
      hint:'Trả lời hoặc để mở câu hỏi trước khi tạo khung truyện.'};
  }
  if(stage==='workspace-draft')return project.draft
    ?{label:`Sang ${workspaceStepLabels.outline}`,target:'workspace-outline'}
    :{label:'Xem đề xuất đã lưu',target:'workspace-draft'};
  if(stage==='workspace-outline')return project.scene_outline||project.screenplay
    ?{label:`Sang ${workspaceStepLabels.script}`,target:'workspace-script'}
    :{label:'Chọn nguồn để bắt đầu dàn cảnh',target:'workspace-outline'};
  if(stage==='workspace-script')return project.screenplay
    ?{label:`${workspaceStepLabels.export} bản đã lưu`,target:'workspace-export'}
    :{label:'Xem nguồn trước khi bắt đầu viết',target:'workspace-script-start'};
  if(stage==='workspace-export')return {label:'Chọn bản đã đọc để xuất',target:'workspace-export-choice'};
  return {label:`Về ${workspaceStepLabels.idea}`,target:'workspace-idea'};
}
export function workspaceFallbackStage(stage:string, briefChanged:boolean) {
  return briefChanged && stage === 'workspace-choices' ? 'workspace-idea' : stage;
}
export function workspaceToolSteps(tool:WorkspaceTool, saved:Project, dirty:boolean) {
  const script=saved.screenplay;
  const written=script?.scenes.filter(s=>s.blocks.some(b=>b.text.trim())).length??0;
  const reviews=saved.screenplay_reviews?.length??0;
  const versions=(saved.screenplay_versions?.length??0)+(saved.scene_versions?.length??0)+saved.versions.length;
  const definitions:Partial<Record<WorkspaceTool,[string,boolean,string][]>>={
    plan:[['Ý tưởng và lựa chọn nguồn',!!saved.idea.trim(),'Nguồn đã lưu cùng dự án.'],[workspaceStepLabels.draft,!!saved.draft,'Mở bản hiện có để chỉnh; không tự tạo lại.']],
    outline:[['Nguồn Story plan',!!saved.draft,'Giữ nguyên nguồn câu chuyện.'],[workspaceStepLabels.outline,!!saved.scene_outline,`${saved.scene_outline?.scenes.length??0} cảnh đã lưu.`],['Nguồn để viết tiếp',!!saved.scene_handoff,'Chỉ đổi nguồn khi bạn chủ động chọn.']],
    write:[['Nguồn dàn cảnh',!!script,'Nguồn được giữ riêng cùng kịch bản.'],['Nội dung các cảnh',written>0,`${written}/${script?.scenes.length??0} cảnh có nội dung đã lưu; chưa đánh giá chất lượng.`]],
    review:[['Bản thảo để đọc',!!script||!!saved.draft,'Góp ý đọc đúng nguồn của từng lượt.'],['Góp ý đã giữ',reviews>0||!!saved.feedback,`${reviews} lượt góp ý cảnh đã lưu. Mở góp ý để đối chiếu nguồn trước khi dùng.`]],
    history:[['Bản đang làm việc',true,`Revision ${saved.revision} đã xác nhận lưu.`],['Các phiên bản trước',versions>0,`${versions} phiên bản được giữ để đọc và khôi phục.`]],
  };
  return [...(definitions[tool]??[]).map(([label,available,detail])=>({label,status:available?'available' as const:'missing' as const,detail})),
    ...(dirty?[{label:'Thay đổi trên màn hình',status:'unsaved' as const,detail:'Đang có sửa chưa xác nhận lưu; bản đã lưu vẫn được giữ.'}]:[])];
}
