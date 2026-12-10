Closes #91

Publish the confirmed SI-05 merged status in the main plan, SI-05 plan and validation report. PR #292 was squash merged into dev at `f9cce234243061bed78afb0491d42cf070a36796`; its final head `3226a2c76089eaf3f7f0e37e78ae3687f76e4d84` has five successful checks and no unresolved review threads.

The update distinguishes the earlier no-merge delivery from the completed merge. It retains the historical fixture results without claiming new model or live acceptance.

Validation:

- RED/GREEN: N/A, documentation only.
- pnpm typecheck, lint, test (34 suites), build and git diff --check passed in the isolated checkout; relative links, anchors and evidence SHA references checked.
- Isolated baseline: dev `43b2efda8467299784f4070bd74169450fc790a6`, branch `docs/si05-merged-status`.
- Scope: documentation only; the original workspace and runtime files are unchanged.

Net PR size: 52 lines added + deleted; no runtime, test or lockfile changes.
