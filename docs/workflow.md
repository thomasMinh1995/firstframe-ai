# Workflow

FirstFrame AI runs a complete end-to-end story development workflow.

```text
IdeaRequest
  |
  v
Transport Validation
  |
  v
IdeaArtifact
  |
  v
ReasoningLayer
  |
  v
ReasoningArtifact
  |
  v
PlanningLayer
  |
  v
PlanningArtifact
  |
  v
StoryPlanArtifact
  |
  v
EvaluationLayer
  |
  v
EvaluationArtifact
  |
  v
GenerateResponse
```

## API Flow

### Project Workflow (P0)

The workspace uses `/api/projects` and pauses for the writer's decisions.

```text
Create/Open Project -> Save Idea -> Clarify -> Answer/Defer Questions
  -> Generate Story Plan -> Edit -> Save -> Review -> Reopen/Revise
```

| Route | Behavior |
| --- | --- |
| `GET/POST /api/projects` | List or create projects. |
| `GET/PUT /api/projects/{id}` | Open or save a project. |
| `POST /api/projects/{id}/analyze` | Analyze the saved idea and return up to three questions without generating a plan. |
| `POST /api/projects/{id}/clarify` | Ask a follow-up while retaining existing questions and answers. The workspace also uses the streaming route. |
| `POST /api/projects/{id}/plan` | Use the saved idea, constraints and answers. Keep unanswered questions open. Save the plan before review. |
| `POST /api/projects/{id}/review` | Evaluate the edited plan without rewriting it. |

Updates and AI actions include the current `revision`. Project updates require `title`, `idea`, `constraints`, `answers` and `draft`, including empty lists or a null draft. The number of answer slots must match the question count. Blank answers leave choices open. SQLite saves check the revision atomically, including after AI work, so a late response cannot overwrite newer work. The default project store is `backend/.data/projects.sqlite3`.

Feedback is current only when the idea, constraints, questions, answers, draft and writing choice match the reviewed content. A recorded feedback target must also match the current writing target. Editing those fields marks old feedback as outdated. Changing a brief archives its previous questions and answers, including answers submitted in the same save. Reanalysis keeps answers only for unchanged questions and archives the old set before replacing it. Earlier choices remain visible for reference and are not automatically carried into a different brief.

Versions preserve drafts, their source questions/answers, and feedback before replacement and after review. Restoring a version replaces only the story plan, retaining the current brief and earlier versions. Existing database records remain readable through defaults for the added history fields; old feedback without question context is marked outdated without deleting it.

### Interface and writing languages

The browser uses `ff_ui_language` for interface copy. The API resolves a new writing command from the saved `response_language` and the source of that command. The editable choice accepts `vi`, `en` or `auto`. A legacy project update that omits the choice preserves its saved value.

| Operation | Idea used by `auto` | What stays fixed |
| --- | --- | --- |
| Analyze, clarify, plan and review | The saved project idea | Existing questions and answers keep their wording when asking a follow-up. |
| Suggest or develop scenes, propose staging | The outline's source idea | The proposal keeps the source and target used to create it. |
| Write a scene, revise dialogue or review | The script's source outline idea | The proposal or review keeps its target, scope and source. |
| Create an automatic draft | The initial candidate idea | The run keeps its target across questions, checkpoints and eligible resumes. |
| Download a selection | No new detection | The PDF uses the selected script and the selection's document language. |

An explicit saved choice takes precedence over the source language for new requests. `GET` returns read-only `writing_targets` for `project`, `outline` and `screenplay`. A null value means the source is absent or the language is unclear. Older APIs may omit the entire preview. Never send computed targets back in a project update. Check `applicable_*` and `current_screenplay_review_ids` again before applying a result.

If detection is inconclusive, `response_language_required` prompts the writer to choose before inference. With trial checks enabled, a clear mismatch can produce `generated_language_mismatch`. Read the error code on ordinary responses, the error event on a stream, or the saved status of a generation or draft. A saved plan can outlive a failed review. Resolve a stale revision or an uncertain request by inspecting saved state before trying again.

A script's `writing_language` tracks its version. A change to the project setting alone leaves that version intact. An accepted proposal carries its target forward. A manual text edit uses the newly saved choice or the source idea and keeps the last known language if detection is inconclusive. A selection freezes `document_language` when available. Existing selections without it retain the legacy export rules.

See [setup and rollback](setup/bilingual-writing.md) and the [model evaluation](evaluations/writing-language/README.md).

### Original Generation API

`POST /api/generate`

This endpoint uses the request's own `idea` and optional `response_language`. Provider errors on 502, 503 and 504 preserve the existing response body and carry the error code in `X-FirstFrame-Error`.

Request:

```json
{
  "idea": "A retired father wants to meet his daughter one last time before she leaves Vietnam."
}
```

Response:

```json
{
  "analysis": {},
  "story_plan": {},
  "evaluation": {}
}
```

The response is transport-friendly JSON, not raw internal artifacts.

## Reasoning Step

The Reasoning Layer:

- receives the user's idea;
- identifies what is present;
- identifies missing information;
- produces mentor-style notes/questions;
- returns a `ReasoningArtifact`.

Current implementation: OpenAI or local Ollama structured response using `story_mentor_prompt.md`.
The mentor asks zero to three questions about consequential unresolved choices,
grounded in the creator's brief rather than a mandatory story template.

## Planning Step

The Planning Layer:

- loads `story_planner_prompt.md`;
- selects definitions and craft guidance from short-film knowledge files;
- excludes worked stories, beginner examples and plot-pattern templates from live context;
- uses the reasoning artifact as input;
- requests a structured `story_plan` object from the selected provider;
- validates the result with `_PlanningOutput`;
- maps it into a `PlanningArtifact`.

The compact 3B profile still omits the knowledge block. Author facts and answers are never
filtered; narrative examples remain available offline for review and evaluation.
See [reference isolation](testing/reference-isolation.md) for tests and limitations.

Planning fields include working title, logline, characters, conflict, beginning, middle, ending, theme, visual style, tone, and production notes.

## Evaluation Step

The Evaluation Layer:

- loads `script_critic_prompt.md`;
- loads `story_rubric.json`;
- evaluates the generated plan;
- validates scores and feedback with `_EvaluationOutput`;
- maps feedback into `EvaluationArtifact` findings.

Rubric scores are strongly typed:

- story clarity;
- character;
- conflict;
- emotional impact;
- ending;
- production feasibility.

## Frontend Experience

While the backend runs, the frontend shows a Thinking Timeline:

```text
Understanding idea -> Emotional core -> Planning -> Evaluation -> Preparing Story Plan
```

After generation completes, the UI shows:

- Story Flow visualization;
- Analysis card;
- Story Plan card;
- Evaluation card with score indicators.

## Why Harness Owns Workflow

Reasoning, planning, and evaluation are shared creative workflow concerns. They should not be duplicated inside each domain or controller.

The Harness controls order. Domains provide assets. Providers execute model calls.

## Why This Is Not A Chatbot

A chatbot responds directly to a message.

FirstFrame AI routes every request through a fixed creative reasoning pipeline with explicit artifacts, domain knowledge, structured output validation, and evaluation. This makes the system easier to test, extend, and explain during a demo.

