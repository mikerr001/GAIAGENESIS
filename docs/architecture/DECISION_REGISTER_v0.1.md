# GAIAGENESIS — Architecture Decision Register

**Version:** 0.1  
**Status:** Proposed decisions for review  
**Parent:** Master Product & System Architecture v0.3  
**Purpose:** Make consequential architectural choices explicit, record their status and prevent accidental commitment through implementation.

A decision marked **PROPOSED** is a recommendation, not an approved immutable constraint. A decision marked **ACCEPTED** requires explicit project-owner approval and a recorded date. This register does not override the scientific Master Specification.

---

## ADR-001 — Project-centric product model

**Status:** PROPOSED  
**Context:** GAIAGENESIS must support users starting new design efforts with different objectives and environments. A single fixed underwater or greenhouse workflow would constrain future use.

**Decision:** Treat a project as the primary workspace and lifecycle unit. Projects can start blank, from a domain template, by copying an existing project or by importing a package.

**Consequences:**
- requirements, design, scenarios, models, datasets, studies, runs and decisions belong to projects;
- templates are optional generators, not separate applications;
- project identity and revision history become core platform concepts;
- the product can support custom engineered systems while initially specialising in enclosed agriculture.

**Alternatives considered:** one application per domain; one global simulation workspace without project boundaries.

**Review trigger:** if project-level versioning or collaboration introduces unacceptable complexity.

---

## ADR-002 — Engineering Design and Biosphere Simulation are distinct connected environments

**Status:** PROPOSED  
**Context:** Physical design and scientific simulation require different concepts and workflows, but they must exchange geometry, parameters, boundaries and results.

**Decision:** Provide two principal environments with a versioned design-to-simulation contract and simulation-to-design feedback links.

**Consequences:**
- design can progress without a simulation model;
- a study pins a design snapshot;
- geometry and component changes can invalidate dependent studies;
- simulation results can be attached to design objects without silently modifying them.

**Alternatives considered:** a single undifferentiated workspace; a drawing-only application with a separate simulator and no traceable bridge.

**Review trigger:** if user research shows a different workspace structure materially improves workflows.

---

## ADR-003 — Modular monolith before microservices

**Status:** PROPOSED  
**Context:** The platform needs clear package boundaries, local/offline use and integration with the existing Python core. Early microservices would add deployment and operational complexity.

**Decision:** Start with a modular monolith for application services and domain modules. Keep external model execution isolated behind adapters. Extract services only when justified by scaling, security, collaboration or deployment needs.

**Consequences:**
- fewer operational dependencies for the first usable release;
- clear internal service contracts remain necessary;
- module boundaries must be tested to prevent accidental coupling;
- later extraction remains possible if interfaces are respected.

**Alternatives considered:** microservices from the beginning; a single unstructured Python package.

**Review trigger:** measured need for independent scaling, remote deployment or isolation beyond subprocess boundaries.

---

## ADR-004 — Preserve the scientific core independently of the UI

**Status:** PROPOSED  
**Context:** The current repository already contains a tested accounting/simulation core and CLI. UI development must not make those capabilities dependent on a web framework.

**Decision:** The UI calls application services; application services call domain/core modules. The CLI remains supported and should reuse the same application/domain operations where appropriate.

**Consequences:**
- headless execution and automated tests remain possible;
- UI framework changes do not require rewriting scientific calculations;
- scientific methods are not duplicated in frontend code.

**Alternatives considered:** implement calculations in UI event handlers; replace CLI with UI-only workflows.

**Review trigger:** only if the core API cannot support a required workflow without a justified refactor.

---

## ADR-005 — External models remain independent and adapter-mediated

**Status:** PROPOSED  
**Context:** Upstream tools have different languages, licences, dependencies, scientific scopes and release cycles.

**Decision:** Preserve upstream source projects and pinned revisions. Integrate through explicit adapters and versioned contracts; do not merge their internals into a common source tree.

**Consequences:**
- model-specific dependencies can be isolated;
- licences and versions remain traceable;
- adapters own translation, not the underlying scientific algorithms;
- unavailable or incompatible models do not block the core application.

**Alternatives considered:** rewrite all tools in one language; import upstream internals directly throughout the core.

**Review trigger:** a specific integration demonstrates that another method is materially safer and maintainable without violating licence or provenance requirements.

---

## ADR-006 — Filesystem-backed project persistence as the first implementation candidate

**Status:** PROPOSED  
**Context:** Local-first/offline workflows and inspectable project packages are priorities. A database may be unnecessary for a single-user vertical slice.

**Decision:** Begin with a versioned filesystem project package and atomic persistence semantics. Keep a storage interface so a database or object store can be added later.

**Consequences:**
- project files are portable and inspectable;
- schema migrations and path security are essential;
- concurrent editing is initially limited;
- large data and run artefacts require external storage references and hashes.

**Alternatives considered:** database-first architecture; storing every artefact in Git.

**Review trigger:** concurrent access, query complexity, project scale or integrity requirements exceed filesystem capabilities.

---

## ADR-007 — User-created models are first-class, but never trusted by default

**Status:** PROPOSED  
**Context:** Users should be able to bring models and code without requiring GAIAGENESIS to implement every solver.

**Decision:** Support a documented model manifest and adapter protocol. New model packages begin untrusted and require schema/contract tests and isolated execution.

**Consequences:**
- extensibility does not require core rewrites;
- model registration is separate from scientific acceptance;
- execution security and resource limits are necessary;
- user code may be blocked on unsupported platforms or missing runtimes.

**Alternatives considered:** allow arbitrary scripts to execute inside the application; support only built-in models.

**Review trigger:** a mature plugin sandbox or remote worker architecture is available and reviewed.

---

## ADR-008 — Evidence status is separate from software capability status

**Status:** PROPOSED  
**Context:** A model may execute correctly while being scientifically unsuitable for the intended question.

**Decision:** Track software state (implemented, tested, contract-tested, runtime-tested, unavailable) separately from evidence state (exploratory, calibrated, validated within domain, etc.).

**Consequences:**
- UI and reports must display both dimensions;
- passing software tests cannot promote scientific evidence;
- validation claims require scoped, independent evidence and declared criteria.

**Alternatives considered:** one global “ready” status.

**Review trigger:** review terminology with domain reviewers, but retain the separation.

---

## ADR-009 — Templates are optional, versioned project generators

**Status:** PROPOSED  
**Context:** Underwater and Kenyan ASAL cases are foundational, but users must be able to design custom systems.

**Decision:** Provide templates that preconfigure suggested requirements, subsystem groups, parameter prompts, model hints and study examples. Templates do not hard-code topology or scientific defaults.

**Consequences:**
- blank projects remain first-class;
- template values carry provenance and status;
- template updates cannot silently mutate existing projects.

**Alternatives considered:** fixed domain-specific applications; one mandatory wizard per project type.

**Review trigger:** additional domains require a different project-generation mechanism.

---

## ADR-010 — AI assistance is advisory and changes are reviewable

**Status:** PROPOSED  
**Context:** The platform may offer requirement drafting, model/data discovery, diagnostic explanation and design assistance. Unreviewed AI edits could corrupt engineering assumptions.

**Decision:** Assistant output is labelled as suggestion or generated content. Changes to project artefacts are previewed, attributable and require confirmation. AI cannot approve safety-critical design or promote evidence status.

**Consequences:**
- assistant actions are auditable;
- users remain responsible for design decisions;
- AI service outages do not block core workflows.

**Alternatives considered:** autonomous agent that edits and approves designs.

**Review trigger:** only after a safety, governance and human-oversight framework is specified.

---

## ADR-011 — Local-first core with optional remote computation

**Status:** PROPOSED  
**Context:** Users may have modest hardware or unreliable connectivity. Some specialist solvers need more resources.

**Decision:** Keep project editing, metadata, core accounting and supported lightweight analyses local. Add remote workers as optional execution targets with explicit data-transfer and authentication controls.

**Consequences:**
- the platform remains useful offline;
- heavy solver support is not promised on every device;
- job manifests must record execution environment;
- remote execution is a separate security boundary.

**Alternatives considered:** cloud-only application; attempt to run every solver on mobile hardware.

**Review trigger:** actual user deployment requirements and solver resource profiles.

---

## ADR-012 — The first release is a complete vertical slice, not a feature catalogue

**Status:** PROPOSED  
**Context:** A broad product vision can lead to disconnected screens and partially implemented modules.

**Decision:** Prioritise one end-to-end workflow: create project → requirements → physical system → study → available model execution → traceable results → design revision → comparison → export.

**Consequences:**
- fewer capabilities are included initially;
- every included feature must work end-to-end;
- advanced CAD, CFD, FEA, validated crop models and autonomous design remain future work until supported.

**Alternatives considered:** implement many isolated screens; attempt the full long-term platform in one release.

**Review trigger:** the vertical slice is demonstrated with real users and new priorities are evidence-based.

---

## Unresolved decisions

These remain open and must not be silently hard-coded:
1. UI framework and frontend packaging.
2. Geometry kernel and neutral CAD formats.
3. Final project archive format.
4. Database migration threshold and backend.
5. Model SDK languages and distribution.
6. Remote worker protocol and identity model.
7. Collaboration and permission implementation.
8. Crop physiology model selection and validation criteria.
9. First structural, thermal, hydraulic and optical solver choices.
10. Dataset connector priorities and legal review process.

Each resolved decision should receive its own ADR or a dated status update here.

## Approval record

No decision in this initial register is marked ACCEPTED. The project owner should approve, amend or reject each proposal before it is treated as a locked architectural constraint.
