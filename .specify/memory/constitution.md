<!--
Sync Impact Report
Version change: N/A → 1.0.0
Modified principles: initial creation (no prior principles to compare)
Added sections:
- Core Principles
- Additional Constraints & Quality Standards
- Development Workflow, Reviews & Quality Gates
- Governance
Templates requiring updates:
- ✅ .specify/templates/plan-template.md (copied from templates/plan-template.md)
- ✅ .specify/templates/spec-template.md (copied from templates/spec-template.md)
- ✅ .specify/templates/tasks-template.md (copied from templates/tasks-template.md)
Follow-up TODOs:
- None
-->

# Spec Kit Repository Constitution

## Core Principles

### I. Spec-Driven Development

Specifications MUST lead implementation. Every meaningful change to this repository
SHOULD be grounded in an explicit spec or clearly scoped task that captures the
intent, user impact, and acceptance criteria before substantial coding begins.

Implementations MUST treat specs, plans, and task lists as first-class artifacts:
they are maintained in version control, reviewed like code, and updated when
behavior changes. Ad-hoc "vibe coding" that bypasses this flow is NOT allowed
for core features.

**Rationale**: This project exists to demonstrate and refine Spec-Driven
Development. The repository itself MUST model the process it promotes so that
examples, templates, and tooling remain trustworthy and internally consistent.

### II. Tooling & CLI First

The `specify` CLI and related automation MUST remain the primary interface for
bootstrapping projects, running workflows, and keeping artifacts in sync.
Core flows (constitution, spec, plan, tasks, implement) MUST be executable via
repeatable commands, not only through manual editing.

Any new capability that is expected to be used more than once SHOULD be exposed
through automation (CLI, scripts, or templates) rather than bespoke one-off
instructions. Changes that break or bypass these flows MUST either be rejected
or accompanied by corresponding updates to the tooling.

**Rationale**: Spec Kit is a toolkit, not just a set of documents. Treating the
CLI as the primary surface ensures reproducibility, lowers onboarding cost, and
prevents documentation from drifting away from actual behavior.

### III. Test-First & Safety

Behavioral changes that can be tested MUST have automated coverage, either by
extending existing tests or adding new ones. For new flows and major refactors,
contributors SHOULD use a test-first or at least test-parallel approach where
examples and expected behavior are captured before or alongside the code.

Critical paths (project initialization, core templates, constitution and spec
commands, and upgrade flows) MUST have regression tests. CI MUST remain green;
breaking tests without an immediate, justified fix is not allowed.

**Rationale**: This project is used as a reference for production workflows.
Test discipline protects users from regressions and ensures that examples of
Spec-Driven Development remain credible in real-world environments.

### IV. Templates as Source of Truth

Templates (constitution, spec, plan, tasks, and command prompts) are canonical.
Generated artifacts MUST either be derivable from these templates or clearly
document where they intentionally diverge.

When behavior, guidance, or process changes, the relevant template MUST be
updated as part of the same change set. Downstream generated files may be
regenerated or updated, but no long-lived behavior may depend on hand-edited
copies that contradict the templates.

**Rationale**: Spec Kit is distributed through templates that other projects
copy. Keeping templates as the single source of truth reduces drift between the
toolkit and its consumers and makes upgrades easier to reason about.

### V. Simplicity, Performance & UX

Implementations MUST favor simple, understandable designs over cleverness.
New abstractions, layers, or dependencies MUST be justified by concrete needs
(capabilities, performance, or maintainability) rather than hypothetical future
requirements.

Examples, quickstarts, and generated projects MUST provide a consistent,
coherent user experience. Where performance characteristics are observable
(e.g., CLI responsiveness, scaffolding time), they SHOULD meet reasonable
expectations for modern developer tools; obvious regressions MUST be
investigated and either fixed or documented.

**Rationale**: As a reference toolkit, Spec Kit needs to be both instructive and
pleasant to use. Simplicity keeps the project maintainable, while explicit
attention to UX and performance ensures that the toolkit demonstrates good
engineering trade-offs.

## Additional Constraints & Quality Standards

This section refines the principles above into concrete, testable standards for
working in this repository and for the projects it bootstraps.

- **Code quality**
  - Core logic MUST be readable without prior context; long or complex flows
    SHOULD be decomposed into smaller, named units.
  - Public APIs, templates, and CLI surfaces MUST have clear, up-to-date
    documentation, including examples where appropriate.
  - Breaking changes to user-facing behavior MUST be called out in release
    notes or upgrade guides.

- **Testing standards**
  - For new user-visible behavior, at least one of: unit, integration, or
    end-to-end test MUST exist before the change is considered complete.
  - Tests MUST be deterministic, isolated, and fast enough to run in CI on
    every change to affected areas.
  - Where behavior is primarily expressed in markdown (e.g., templates), tests
    MAY be implemented as structure or snapshot checks instead of code-level
    tests, but MUST still be automated.

- **User experience consistency**
  - Generated file layouts, section headings, and command names MUST remain
    consistent across templates unless there is a deliberate, documented
    migration.
  - Examples in `README`, `docs`, and templates MUST use the same canonical
    command forms and flows unless explicitly marked as legacy.
  - Error messages and guidance from tooling SHOULD be actionable and point to
    the relevant documentation when possible.

- **Performance expectations**
  - CLI operations that run in the critical path for development (e.g.,
    `specify init`, spec/plan/tasks generation) SHOULD complete within a
    reasonable time for typical projects; severe regressions MUST be
    investigated.
  - Long-running operations MUST provide progress feedback or clear logging so
    that users understand what is happening.

## Development Workflow, Reviews & Quality Gates

The following workflow and quality gates operationalize the principles above.

- **Workflow**
  - Use the `/speckit.*` commands (constitution, specify, plan, tasks,
    implement) as the default path for feature work in projects that consume
    Spec Kit.
  - Within this repository, substantial changes to templates, scripts, or CLI
    behavior SHOULD be guided by a short internal spec or issue describing the
    problem, constraints, and acceptance criteria.

- **Code review**
  - Every non-trivial change MUST be reviewed by at least one maintainer.
  - Reviews MUST verify: alignment with this constitution, impact on templates
    and generated projects, and adequacy of tests and documentation.
  - When reviewers approve exceptions to these principles (e.g., temporary
    shortcuts), they MUST be documented in the PR description and, where
    relevant, in follow-up TODOs or issues.

- **Quality gates**
  - CI MUST pass for all changes merged to the main branch.
  - Changes that affect initialization flows, templates, or slash command
    behavior MUST be exercised at least once end-to-end (locally or in tests)
    before merge.
  - When updating examples or documentation that describe the `/speckit.*`
    workflow, reviewers MUST ensure that the described flow matches actual
    behavior.

## Governance

This constitution defines how Spec Kit is maintained and how its principles are
applied to both this repository and the projects it generates.

- **Authority & scope**
  - This constitution supersedes informal practices and prior undocumented
    conventions for this repository.
  - Where documentation, code comments, or examples conflict with this
    constitution, the constitution MUST be treated as correct and the other
    artifacts updated.

- **Amendments**
  - Amendments MUST be made via pull request that:
    - Clearly describes the motivation and expected impact.
    - Identifies which principles or sections are being added, removed, or
      materially changed.
    - Includes any necessary updates to templates, scripts, or documentation.
  - Each amendment MUST bump the `CONSTITUTION_VERSION` according to semantic
    versioning:
    - **MAJOR**: Backward-incompatible changes to principles or governance, or
      removal/redefinition of existing principles.
    - **MINOR**: New principles or sections, or substantial expansion of
      existing guidance.
    - **PATCH**: Clarifications, wording improvements, and non-semantic fixes.

- **Versioning & review**
  - The version, ratification date, and last amended date in this document MUST
    match the change history of the repository and PRs that modify it.
  - When the constitution changes, maintainers MUST consider whether any
    example projects, docs, or marketing materials require updates to remain
    consistent.

- **Compliance expectations**
  - Maintainers and contributors are expected to read and understand this
    constitution before making substantial changes.
  - For significant features or refactors, reviewers SHOULD explicitly confirm
    in PR discussions that the change has been checked against the relevant
    principles (spec-first, tooling-first, test discipline, templates as
    source of truth, simplicity/UX).
  - Projects generated from Spec Kit are encouraged to adopt and adapt these
    principles, but MAY define their own constitutions. In such cases, the
    project-specific constitution governs behavior in that project, while this
    document governs the toolkit itself.

**Version**: 1.0.0 | **Ratified**: 2026-03-08 | **Last Amended**: 2026-03-08

