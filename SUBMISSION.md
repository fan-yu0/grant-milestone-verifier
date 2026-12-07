# Portal submission

## Category

Builder -> Intelligent Contract

## Description (English, under 1,000 characters)

Grant Milestone Verifier is a reusable GenLayer primitive for grant programs. A program manager registers a public grant agreement, the grantee, the required deliverable mask and a due date. A grantee submits a milestone with a public evidence page, and anyone can trigger adjudication. Validators independently fetch the agreement and the evidence, then extract which deliverables are actually proven: code, demo, docs, tests and adoption. Consensus is reached on the deliverable mask and evidence consistency. Deterministic contract code approves when every required bit is present, marks partial when some are missing, blocks late submissions or milestones with no required deliverable, and routes unreadable or contradictory evidence to human review. The submission date is bound to the trusted transaction date, so a caller cannot backdate a post-deadline milestone. The release signal returns false after the parent grant is withdrawn. The extracted mask and full reasoning are stored on-chain, and other contracts consume is_milestone_approved(milestone_id) to release a tranche. Ships source, 18 direct-mode tests including backdated-submission and post-withdrawal regression cases, an example grant agreement and milestone report.

## Live evidence

- Repository: https://github.com/fan-yu0/grant-milestone-verifier
- Grant agreement: https://raw.githubusercontent.com/fan-yu0/grant-milestone-verifier/master/examples/grant-agreement.md
- Milestone evidence: https://raw.githubusercontent.com/fan-yu0/grant-milestone-verifier/master/examples/milestone-report.md
- Contract: `0x0Ae2D735c224B5B6827FC690B22469182006C5c9`
- Deploy transaction: `0xe3533a08a19dc757a0250d1795e4f64b65cea4475ac04faf6129ca1246efea6f`
- Grant registration transaction: `0x12e53ffb923ad95ca29b77c1ab376427a5e29db8cbeab4ad1f9495e463b0f7f4`
- Milestone submission transaction: `0xf9f963e31707ced5214808eb0853ed9145fd82706d3c7701d2f92918f6664353`
- Assessment transaction: `0xd7f44dbee41e12dae29748ba0256e2983210b90edb39c023e7c640b94635ee47`
- Withdrawal transaction: `0x70e3eaaa8fa8bc76b1568e7d0400aa495b4870c2deb5c557a4b022791565eb85`
- Live milestone: `ms-v2`, submitted on the trusted transaction date `2026-12-07`
- Live decision: `APPROVED` - code, demo, docs and tests evidenced, `present_mask=15`, `missing_mask=0`
- Release check: `is_milestone_approved` returned `true` before the grant withdrawal and `false` after it

## Reviewer checklist

- Persistent grant and milestone state with a clear lifecycle.
- Permissionless evidence submission and re-assessment; publisher-only withdrawal.
- Submission date is bound to the trusted transaction date; a backdated post-deadline claim reverts.
- Validators independently re-fetch both the agreement and the evidence.
- The LLM extracts a constrained deliverable mask; the decision stays deterministic.
- Unreadable, contradictory, late, or empty-deliverable cases fail closed or block.
- Withdrawing the parent grant invalidates an already-approved milestone's release signal.
- Source, tests, examples and documentation are public.
