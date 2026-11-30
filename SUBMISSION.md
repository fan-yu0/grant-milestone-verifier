# Portal submission

## Category

Builder -> Intelligent Contract

## Description (English, under 1,000 characters)

Grant Milestone Verifier is a reusable GenLayer primitive for grant programs. A program manager registers a public grant agreement, the grantee, the required deliverable mask and a due date. A grantee submits a milestone with a public evidence page, and anyone can trigger adjudication. Validators independently fetch the agreement and the evidence, then extract which deliverables are actually proven: code, demo, docs, tests and adoption. Consensus is reached on the deliverable mask and evidence consistency. Deterministic contract code approves when every required bit is present, marks partial when some are missing, blocks late submissions or milestones with no required deliverable, and routes unreadable or contradictory evidence to human review. The extracted mask and full reasoning are stored on-chain, and other contracts consume is_milestone_approved(milestone_id) to release a tranche. Ships source, 16 direct-mode tests, an example grant agreement and milestone report.

## Live evidence

- Repository: https://github.com/fan-yu0/grant-milestone-verifier
- Grant agreement: https://raw.githubusercontent.com/fan-yu0/grant-milestone-verifier/master/examples/grant-agreement.md
- Milestone evidence: https://raw.githubusercontent.com/fan-yu0/grant-milestone-verifier/2fc37c7bbf554be4651e12a4b353d4b1b3d01982/examples/milestone-report.md
- Contract: `0xC3A68974608A62F6e33c22c5F8f7B6E6767c8dEF`
- Deploy transaction: `0x699d72fcb9248743f617a6660df15055b2310a09a25aeaafa2195e76489c90b5`
- Milestone submission transaction: `0xe8784b4397201469596545e1dd0fe71650fab2f46bdb86962343a9f6a3b92582`
- Assessment transaction: `0x32c892488eed86788a89ccd9f1520dc775435293fcaf2411228732d18b17c9b0`
- Live milestone: `ms-03`
- Live result: `APPROVED` - code, demo, docs and tests evidenced, `present_mask=15`, `missing_mask=0`

## Reviewer checklist

- Persistent grant and milestone state with a clear lifecycle.
- Permissionless evidence submission and re-assessment; publisher-only withdrawal.
- Validators independently re-fetch both the agreement and the evidence.
- The LLM extracts a constrained deliverable mask; the decision stays deterministic.
- Unreadable, contradictory, late, or empty-deliverable cases fail closed or block.
- Source, tests, examples and documentation are public.
