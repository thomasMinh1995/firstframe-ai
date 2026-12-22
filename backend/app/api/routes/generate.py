from fastapi import APIRouter, HTTPException, status

from app.api.ai_usage import AI_REQUEST_DEPENDENCIES
from app.api.schemas import (
    AnalysisNoteResponse,
    AnalysisResponse,
    EvaluationFindingResponse,
    EvaluationResponse,
    GenerateResponse,
    IdeaRequest,
    StoryPlanResponse,
    StoryPlanSectionResponse,
)
from app.application.ai_provider import (
    MalformedProviderResponseError,
    MissingProviderConfigurationError,
    ProviderRequestError,
    ProviderTimeoutError,
)
from app.application.dataset import capture_workflow
from app.application.language import LanguageSelectionRequired, WritingLanguage, resolve_writing_target
from app.application.workflow import HarnessRun, create_story_generation_service
from app.core.artifacts import Constraint

router = APIRouter(prefix="/api", tags=["generation"])


@router.post("/generate", response_model=GenerateResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def generate(request: IdeaRequest) -> GenerateResponse:
    try:
        target = resolve_writing_target(request.idea, request.response_language)
        with capture_workflow("generate", request.model_dump(mode="json")) as dataset:
            run = get_story_generation_service().generate(
                response_language=target,
                idea_text=request.idea,
                domain_id=request.domain_id,
                constraints=tuple(
                    Constraint(name=f"constraint-{index + 1}", value=constraint)
                    for index, constraint in enumerate(request.constraints)
                ),
            )
            response = _to_response(run, target)
            if dataset is not None:
                dataset.complete(response.model_dump(mode="json"))
            return response
    except LanguageSelectionRequired as error:
        raise HTTPException(422, str(error)) from error
    except MissingProviderConfigurationError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI provider is not configured.",
        ) from error
    except ProviderTimeoutError as error:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="AI provider timed out.",
        ) from error
    except (ProviderRequestError, MalformedProviderResponseError) as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI provider failed to generate a structured response.",
        ) from error


def get_story_generation_service():
    return create_story_generation_service()


def _to_response(run: HarnessRun, target: WritingLanguage) -> GenerateResponse:
    return GenerateResponse(
        target_language=target,
        analysis=AnalysisResponse(
            evidence_warning=getattr(run.analysis, "evidence_warning", None),
            target_language=target,
            artifact_id=run.analysis.metadata.artifact_id,
            summary=_analysis_summary(run),
            notes=[
                AnalysisNoteResponse(label=note.label, content=note.content)
                for note in run.analysis.notes
            ],
            missing_information=list(run.analysis.open_questions),
            ai_suggestions=list(getattr(run.analysis, "ai_suggestions", ())),
        ),
        story_plan=StoryPlanResponse(
            evidence_warning=run.story_plan.evidence_warning,
            target_language=target,
            request_id=run.story_plan.metadata.artifact_id,
            domain_id=run.story_plan.metadata.domain_id,
            title=run.story_plan.title,
            logline=run.story_plan.logline,
            sections=[
                StoryPlanSectionResponse(
                    title=section.title,
                    purpose=section.purpose,
                    content=section.content,
                )
                for section in run.story_plan.sections
            ],
        ),
        evaluation=EvaluationResponse(
            target_language=target,
            artifact_id=run.evaluation.metadata.artifact_id,
            revision_notes=run.evaluation.revision_notes,
            passed=run.evaluation.passed,
            rubric_scores={
                finding.criterion_id: finding.score
                for finding in run.evaluation.findings
                if finding.score is not None
            },
            findings=[
                EvaluationFindingResponse(
                    criterion_id=finding.criterion_id,
                    message=finding.message,
                    severity=finding.severity,
                    score=finding.score,
                )
                for finding in run.evaluation.findings
            ],
        ),
    )


def _analysis_summary(run: HarnessRun) -> str:
    return next((note.content for note in run.analysis.notes if note.label == "Analysis summary"), "")
