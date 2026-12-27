<!--
Sync Impact Report
- Version change: template (unversioned) -> 1.0.0
- Ratification rationale: Initial project-specific constitution ratifying SagarWatch-SAR governance rules, environment constraints, scientific integrity policies, context optimization rules, and Spec Kit workflow.
- Modified principles: Replaced template placeholders with 9 core principles (I-IX) covering all 16 mandated engineering rules.
- Added sections:
  - Technical Environment & Baseline Constraints
  - Development Workflow & Quality Gates
  - Spec Kit Delivery Workflow
  - Context Optimization & Resume Protocol
- Removed sections: None (template example comments removed).
- Follow-up TODOs: None. Remove this HTML comment block before committing if desired per Spec Kit guidance.
-->

# SagarWatch-SAR Constitution

## Core Principles

### I. Authoritative Roadmap & Civilian Scope (NON-NEGOTIABLE)

`docs/PROJECT_SPEC.md` v2.0 is the authoritative project roadmap. All development MUST stay strictly within the approved civilian coastal environmental research scope: surface water extent, vegetation assessment, coastal land cover, aggregate environmental change, scientific evaluation, environmental visualization, and reproducible deployment.

- `docs/archive/PROJECT_SPEC_v1.0.md` is historical only and MUST NOT be used as the active roadmap.
- Excluded activities MUST NOT be implemented: military target detection, individual vessel identification or tracking, operational maritime surveillance, AIS association, tactical alerting, or military decision-support systems.
- Material roadmap changes, dataset selection, or scope adjustments MUST receive explicit user approval before implementation.

### II. Preserve Completed Work & Git History

Completed implementations, verified behavior, and existing Git history MUST be preserved. Existing modules MUST NOT be rewritten merely for stylistic preference.

- Reused components include shared Pydantic data contracts, environmental raster metadata schemas, dataset provenance validation, robust NoData compatibility validation, configuration management, windowed raster ingestion, overlapping raster tiling, numerical normalization, CRS/affine preservation, external optical integration tests, provenance documentation, and the existing regression suite.
- Destructive Git operations (force push, destructive reset, or discarding local changes) are prohibited without explicit user authorization.

### III. Modular, Test-Driven Development

All new functionality MUST follow modular, test-driven engineering with clear separation between ingestion, preprocessing, environmental analysis, scientific evaluation, and presentation layers.

- Every implementation change MUST proceed one bounded module at a time.
- Unit and integration tests MUST verify expected behavior, edge cases, and failure modes before implementation is declared complete.
- Invalid inputs MUST raise clear, understandable errors rather than silently degrading or fabricating outputs.

### IV. Single Approved Milestone Delivery

Development MUST advance one approved milestone at a time in alignment with the roadmap in `docs/PROJECT_SPEC.md` v2.0.

- Speculative features outside the active milestone MUST NOT be implemented.
- Incomplete milestones MUST NOT be bundled with future phases.
- The active milestone as of ratification is Step 31 — Environmental dataset preparation (following completed Step 30 synchronization at `5d8cad3`).

### V. Backward Compatibility & Contract Preservation

Existing public interfaces, data contracts, masks, coordinate reference systems (CRS), affine transformations, and explicit radiometric units MUST be preserved unless an approved breaking change is documented.

- Legacy schema records and configuration interfaces retained for compatibility MUST continue passing regression tests.
- Sensor-specific processing MUST be respected; SAR normalization MUST NOT be applied blindly to optical imagery.

### VI. Scientific Integrity, Provenance & Reproducibility

Every scientific claim, classification result, metric, and performance figure MUST originate from documented, reproducible experiments.

- Every acquired research dataset MUST record provenance metadata (dataset identifier, provider, source URL, acquisition and observation dates, sensor/product type, processing level, resolution, CRS, dimensions, bands, NoData representation, SHA-256 checksum, license, and known limitations).
- Test results, research metrics, accuracy values, coverage statistics, dependency versions, and Git commit identifiers MUST NEVER be fabricated.
- Failed experiments, reference-data disagreements, unverified paths, and methodological limitations MUST be documented transparently.

### VII. Security & Repository Hygiene

Credentials, access tokens, secrets, raw satellite datasets, virtual environments, and large generated artifacts MUST NEVER be committed to Git.

- Raw datasets MUST remain under ignored paths (for example `data/raw/`), while manifests, checksums, acquisition procedures, and provenance reports MAY be version controlled.
- Every candidate commit MUST be reviewed for unintended files, secrets, private configuration, and whitespace issues before committing.

### VIII. Verification, Documentation & Phase Gates

No code or documentation milestone may be committed without independent verification, regression testing, and synchronized project documentation.

- Targeted tests MUST pass before running the full regression suite.
- Regression results MUST record the actual command executed, pass/fail/skip counts, and observed execution time.
- `docs/PROJECT_STATUS.md`, `docs/HANDOVER.md`, and active Spec Kit task lists MUST be updated at verified milestones using actual Git commit identifiers.
- A project phase MUST NOT be declared complete until all acceptance criteria for that phase in `docs/PROJECT_SPEC.md` v2.0 are independently verified and documented; passing software unit tests alone does not satisfy scientific phase gates.

### IX. Minimal Complexity & Dependency Discipline

Architectural complexity and new dependencies MUST be minimized.

- New third-party packages MUST be added only when required by an approved milestone and MUST NOT conflict with existing environment versions.
- Simple, readable, maintainable solutions MUST be preferred over speculative abstractions or frameworks.
- Spec Kit tooling MUST remain separate from the project's runtime virtual environment dependencies.

## Technical Environment & Baseline Constraints

- **Operating system**: Windows
- **Shell requirement**: Windows Command Prompt (CMD) only; PowerShell MUST NOT be used for project commands.
- **Python runtime**: Python 3.12.10 in `.venv` (`.venv\Scripts\python.exe`).
- **Tooling**: `uv` 0.14.0, Spec Kit CLI 1.5.1, Antigravity integration (`agy`), Spec Kit script type Python (`py`).
- **Repository**: `https://github.com/sumithreddy11/sagarwatch-sar` (local: `C:\Users\sumit\Projects\sagarwatch-sar`).
- **Verified implementation checkpoint**: `d19701e` (`d19701eedf6a45f713f82aee1b239a1d3856abd2`).
- **Documentation synchronization checkpoint**: `5d8cad3`.
- **Verified regression baseline**: 269 passing tests (expected 263 passed, 6 skipped if the optional external optical fixture is absent; missing-fixture path currently unverified).
- **Current phase**: Phase 1 — Data and Foundation (in progress).
- **Next development milestone**: Step 31 — Environmental dataset preparation.
- **Note**: Actual verified repository state and test output always supersede stale written summaries.

## Development Workflow & Quality Gates

Every approved implementation milestone MUST follow this sequence:

1. Review the relevant section of `docs/PROJECT_SPEC.md` v2.0 and acceptance criteria.
2. Confirm the active milestone and any required user approvals (such as dataset selection or new dependencies).
3. Implement one bounded module with direct workspace edits and minimal unnecessary churn.
4. Execute targeted unit/integration tests and resolve genuine failures.
5. Execute the complete regression suite (`python -m pytest tests -q` in `.venv`).
6. Review `git status`, `git diff`, whitespace checks, and exclusions for secrets or large files.
7. Update `docs/PROJECT_STATUS.md`, `docs/HANDOVER.md`, and active feature task statuses.
8. Commit only verified work with an accurate commit message.
9. Synchronize with GitHub and verify local/remote refs match.

## Spec Kit Delivery Workflow

GitHub Spec Kit is the primary delivery methodology for all subsequent milestones after Step 30. It operates as a workflow layer derived from `docs/PROJECT_SPEC.md` v2.0, never as a replacement for it.

- No retroactive specifications may be generated for completed milestones.
- Each approved milestone MUST follow:
  1. `/speckit-specify` — create a focused feature specification tied to v2.0 requirement IDs.
  2. `/speckit-clarify` — run when material ambiguities exist.
  3. `/speckit-plan` — design against existing modules, interfaces, constraints, and risks.
  4. `/speckit-tasks` — produce ordered, verifiable tasks with explicit acceptance checks.
  5. `/speckit-analyze` — run when cross-artifact consistency checks add value.
  6. `/speckit-implement` — implement approved tasks one module at a time with tests.
  7. `/speckit-converge` — verify implementation against requirements and resolve genuine gaps.
- `/speckit-checklist` SHOULD be used when custom requirement validation checklists add meaningful value.
- Tasks in `tasks.md` MUST be marked complete only with verified evidence.

## Context Optimization & Resume Protocol

To maintain efficiency and continuity across long-term development sessions:

- Treat repository documentation (`AGENTS.md`, `docs/PROJECT_SPEC.md`, `docs/PROJECT_STATUS.md`, `docs/HANDOVER.md`, `docs/DATASET_VALIDATION.md`) and active Spec Kit feature files as persistent project memory.
- Perform full context onboarding once at session start; for subsequent tasks, retrieve only relevant documentation sections and source files.
- Do NOT index or print raw datasets, binary raster files, `.venv`, dependency directories, large logs, or unchanged full source files into conversation.
- Use targeted searches, bounded command outputs, batched independent commands, and direct file edits.
- Keep responses concise: report active task, changed files, measured test results, blockers/approvals, and next action.
- Do NOT repeat completed implementation, research, or passing verification runs without a meaningful change or explicit reason.
- Never claim knowledge of hidden token limits or quota usage unless explicitly exposed by the platform.
- Before context or session limits are reached, stop at a safe checkpoint and persist a compact resume capsule in `docs/HANDOVER.md` (along with updated `docs/PROJECT_STATUS.md` and active `tasks.md`) recording: date, branch, actual commit hash, dirty state, exact test command and result, active task ID, completed work, known limitations, pending approvals/blockers, and exact next executable action.

## Governance

This constitution supersedes ad-hoc engineering practices for SagarWatch-SAR. Where this constitution conflicts with `docs/PROJECT_SPEC.md` v2.0 on project scope or roadmap requirements, the master specification governs project scope and this constitution governs engineering process.

- **Amendment procedure**: Amendments require an explicit user request or approval, documentation of rationale in the Sync Impact Report, semantic version update, and verification that no production code or master specification requirements are altered unintentionally.
- **Versioning policy**: Semantic versioning (`MAJOR.MINOR.PATCH`) applies to this constitution:
  - `MAJOR`: Backward-incompatible governance removals or redefinitions of core principles.
  - `MINOR`: New principle/section additions or materially expanded guidance.
  - `PATCH`: Clarifications, wording adjustments, or non-semantic refinements.
- **Compliance review**: Every milestone commit, Spec Kit artifact review, and phase exit gate MUST confirm compliance with this constitution, `AGENTS.md`, and `docs/PROJECT_SPEC.md` v2.0.
- **Runtime guidance**: Use `AGENTS.md` and the resume capsule in `docs/HANDOVER.md` for day-to-day agent session startup and operational guidance.

**Version**: 1.0.0 | **Ratified**: 2026-12-27 | **Last Amended**: 2026-12-27
