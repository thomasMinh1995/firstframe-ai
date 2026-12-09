Closes #91

SI-03 failed against the current workspace because its navigation, reader-button and draft-progress selectors were stale. It also sampled critic state before the fixture barrier was ready. The driver now follows the current UI, waits for the barrier and preserves proposal-only legacy requests and all source/data checks.

A new 320px case exposed a 39.59px reading-position shift when feedback widened the reader grid. One scoped CSS declaration keeps the column width stable; the existing 3px threshold is unchanged. The default matrix retains all 13 original groups and adds two 320/390px variants.

Validation on isolated dev baseline `492ed01`:

- RED: original initial case failed twice at the critic-state race; the new 320px layout case failed before the CSS fix.
- GREEN: the same initial case and the complete unfiltered in-repo matrix passed, 15/15 cases, with fake providers and fresh SQLite/dataset stores.
- 158 focused backend tests and 34 frontend suites passed; pnpm typecheck, lint, build and git diff --check passed.
- Source revision/content, context, generation/draft identity, author draft/feedback, PDF selection, focus/scroll and provider-call checks remain covered. No real AI calls, deployment or live-quality acceptance.

Plan: `docs/plans/streaming-interfaces-si05/plan.md`. Report: `docs/testing/streaming-interfaces-si05-2026-12-09.md`.

Net PR size: 125 lines added + deleted; base dev. Raw logs, screenshots and traces are retained locally outside the diff.
