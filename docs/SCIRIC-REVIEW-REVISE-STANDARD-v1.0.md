# SciRIC Review–Revise Standard v1.0

**Normative scope.** Apply this standard to every new or updated SciRIC workflow that critiques, reviews, revises, validates or clears an artifact. Existing mechanisms may satisfy it when executable checks and regression evidence demonstrate the same invariants. The product plugin owns its domain criteria, task execution, specialist authority and acceptance. CRO-FIRST may optimize routing, context and resource allocation. CEE-LAST may learn from verified findings under its scope and approval rules. A conforming plugin runs independently of both. Packaging a local verifier inside a product is permitted. A shared service, background agent or new plugin is unnecessary.

## Required records

| Record | Minimum content |
|---|---|
| Review and finding | Immutable finding ID, round, reviewer identity or role, exact wording, product ID/version/SHA-256, component locator, severity, blocking status, evidence references, requested action and testable acceptance condition |
| Assignment | Finding ID and digest, quote and acceptance condition, responsible authorized specialist, concrete task, permissible outcome and authorized access scope |
| Submission | Assignment digest, actual reviewed before reference, candidate after reference, relevant change or verification explanation, exact evidence references and disposition |
| Independent verification | Finding and submission revision, verifier authorized for the domain and distinct from the producer, checks run, observation, evidence and disposition |
| Deferral | Policy authority, destination gate, responsible specialist, required verification and acceptance condition. It remains open until verified. |
| Re-review dispatch | Target finding IDs, source context and candidate bindings, regression checks, local request digest and justification for any repeat |

Preserve the registry and disposition history in a versioned workspace record through interruption and resume. Carry unresolved findings forward across rounds. A dissenting reviewer opens or keeps a finding open until the domain process reconciles the evidence. An independent reviewer may close only a bound finding they actually verified. A generic PASS supplies no disposition by itself.

## Required transitions

1. **Register and assign.** Read the actual reviewer output, record the quote and evidence, and translate each finding into actionable work. Distinguish product modification, new corroboration, scientific or technical verification, evidence-based rebuttal, authorized deferral, clarification and HOLD. Scope specialist access to the task and data classification.
2. **Verify progress before re-review.** Bind the before bytes to the version the reviewer saw. Check every submission against the assignment and the affected component. Modified products require relevant change and evidence. An unchanged product can advance on new evidence, substantiated rebuttal or valid deferral. Do not treat an output directory, unrelated change, reused evidence or generic completion as progress.
3. **Re-review with relevant context.** Include the open findings, their previous feedback, candidate differences, new evidence and potential regression. Retain authorized access to the complete source. Detect repeated packets and unsupported changes of verdict. A justified repeat needs a recorded reason, expected new information and an approved independent verification path. When progress cannot be established, escalate or HOLD.
4. **Reconcile before acceptance.** Verify that the evidence is intact, current and relevant. Only an authorized independent verification closes a finding. Carry closure forward to a subsequent version only after an appropriate regression check. Preserve domain tests and independent criteria. Final acceptance must clear every required deferred check and all blocking findings. Existing Owner approval and release rules still apply.

The local lifecycle supports OPEN, ASSIGNED, REVISION_SUBMITTED, EVIDENCE_SUBMITTED, REBUTTAL_SUBMITTED, DEFERRAL_SUBMITTED, DEFERRED, VERIFIED_CLOSED, UNRESOLVED and HOLD. Equivalent state names are allowed. Resource limits may pause a workflow and must preserve unresolved quality obligations.

## Evidence and authority

Use workspace-local, hash-bound files when the runtime supports them. Treat integrity checks, applicability checks and scientific judgment as distinct. Role labels in a JSON record do not authenticate an actual independent reviewer. Bind those labels through the plugin’s existing trusted runtime or documented human process. Explicitly name the scope of automated or mocked verification. Follow data classification and release constraints for source files, prompts, screenshots, recordings and published reports.

CRO may choose an authorized specialist or reasoning level, reduce context and reuse valid evidence. It cannot change a criterion or close a finding. Preserve the existing policy excluding Astra from automatic dispatch. CEE may propose scoped lessons after validated closure and may never auto-promote an unvalidated lesson or a private evidence file.

## Release acceptance checklist

- Identify every affected dispatch, correction, re-review and acceptance path. Show where each reads the current findings and consumes the authorized evidence.
- Exercise no consumption, old correction reuse, wrong before hash, unrelated changes, new evidence on unchanged product, rebuttal, valid deferral, PASS with open findings, identical review packets, targeted review and downstream regression, interruption/resume, standalone operation, multi-specialist assignment and reviewer disagreement.
- Replay relevant prior incidents with saved evidence and mocked model output. The CRO-020 reference case must block the stale correction and accept the source-image path without artificially changing the Presenter.
- Verify upgrade and resume behavior, native domain checks and release authority. Report the exact tested version and distinguish source changes, test results, packages, installation and actual use. A known uncovered workflow or unresolved gate prevents an ecosystem-complete claim.

**Operating principle. Review until the candidate qualifies.**
