import { UiError, apiProblem } from "./uiProblems";
import { authenticatedFetch } from "./authRequest";
import {projectRequest,type Project} from './projectsApi';
import type {Screenplay,ScreenplaySelectionInput} from './screenplayTypes';

export async function selectReadScreenplay(source:Project,input:ScreenplaySelectionInput,read:Screenplay,previewRevision?:number):Promise<Project> {
  const target=input.source_version_id==='current'?source.screenplay:source.screenplay_versions?.find(v=>v.id===input.source_version_id)?.screenplay;
  if(!target||JSON.stringify(target)!==JSON.stringify(read))throw new UiError('Bản để xuất đã đổi trong lúc lưu. Hãy đọc lại và chọn đúng bản trước khi tải PDF.', {code:'export_changed'});
  if(previewRevision!==undefined&&source.revision!==previewRevision)throw new UiError('Bản lưu đã đổi sau khi đối chiếu ảnh. Hãy xem lại bản đọc trước khi chọn.', {code:'export_changed'});
  return projectRequest(`/${source.id}/screenplay-selections`,'POST',{revision:source.revision,...input});
}

export async function downloadScreenplayPdf(projectId:string,selectionId:string,includeImages=false):Promise<void> {
  const base=process.env.NEXT_PUBLIC_API_BASE_URL??'http://localhost:8000';
  const query=includeImages?'?include_images=true':'';
  const response=await authenticatedFetch(`${base}/api/projects/${encodeURIComponent(projectId)}/screenplay-selections/${encodeURIComponent(selectionId)}/pdf${query}`,{cache:'no-store',signal:AbortSignal.timeout(45_000)})
    .catch(() => { throw new UiError('PDF download interrupted', {code:'pdf_download'}); });
  if(!response.ok){const error=await response.json().catch(()=>null);const problem = apiProblem(response.status, error);
    throw new UiError('Chưa tải được PDF. Bản đã chọn vẫn giữ, bạn có thể thử lại.',
      problem.code === 'temporarily_unavailable' ? {code:'pdf_download'} : problem);}
  const blob=await response.blob();
  if(!response.headers.get('content-type')?.startsWith('application/pdf')||await blob.slice(0,5).text()!=='%PDF-')throw new UiError('Chưa nhận được tệp PDF hợp lệ. Bản đã chọn vẫn giữ.',{code:'invalid_pdf'});
  const filename=response.headers.get('content-disposition')?.match(/filename="([a-zA-Z0-9.-]+)"/)?.[1]??`screenplay-${selectionId}.pdf`;
  const url=URL.createObjectURL(blob),link=document.createElement('a');
  try{link.href=url;link.download=filename;document.body.appendChild(link);link.click();}
  finally{link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
}
