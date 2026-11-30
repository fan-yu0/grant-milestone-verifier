# Grant Milestone Verifier

A reusable GenLayer primitive for grant programs.

A program manager registers a public grant agreement, the grantee, the
required deliverable mask, and a due date. A grantee submits a milestone with
a public evidence page. Anyone can trigger an assessment. Validators fetch the
agreement and the evidence themselves and independently extract which
deliverables are actually proven. Deterministic contract code then approves,
partially approves, blocks, or routes the milestone to human review.

The grantee's summary is never trusted, and the decision is not a prompt
result: the extracted mask is data, and the decision is a pure function over
that mask and the recorded due date.

## Why this needs GenLayer

"Did this milestone actually deliver what the grant promised?" is a judgment
about unstructured evidence: a repository, a demo, documentation, test output.
An EVM cannot read those pages, and a single program officer becomes the party
that decides whether money is released. GenLayer validators each fetch the
evidence, agree on the deliverable mask, and only then does the deterministic
release rule run.

## Deliverable policy (`grant-milestone-v1`)

| Bit | Deliverable |
| --- | --- |
| 1 | Code or source repository |
| 2 | Live demo, deployed artifact, or runnable example |
| 4 | Documentation |
| 8 | Tests or CI evidence |
| 16 | Adoption metrics (optional unless required) |

Decision order:

1. Evidence is unreadable, contradictory, or off-topic -> `REVIEW_REQUIRED`.
2. Submitted after the grant's due date -> `BLOCKED`.
3. Every required bit is present -> `APPROVED`.
4. No required bit is present -> `BLOCKED`.
5. Some required bits are missing -> `PARTIAL`.

`present_mask`, `missing_mask`, consistency and the full reasoning trail are
stored on-chain, so a program officer can audit the result.

## Contract interface

| Function | Type | Notes |
| --- | --- | --- |
| `register_grant(grant_id, program, grantee, agreement_url, required_mask, due_date)` | write | Validates IDs, HTTPS agreement URL, 1..31 mask, real calendar date |
| `submit_milestone(milestone_id, grant_id, title, evidence_url, submitted_on)` | write | Permissionless evidence submission; records the submitter |
| `assess(milestone_id)` | write | Permissionless re-assessment; runs the consensus read |
| `withdraw_milestone(milestone_id)` | write | Grant publisher only |
| `withdraw_grant(grant_id)` | write | Grant publisher only |
| `get_grant(grant_id)` | view | Grant terms and required bits |
| `get_milestone(milestone_id)` | view | Decision, present/missing masks, consistency, reasoning |
| `is_milestone_approved(milestone_id)` | view | Boolean release signal for escrow or payout contracts |
| `list_by_grant(grant_id)` | view | Milestone ids for a grant |
| `policy_meta()` | view | Frozen bits and decision values |

Other contracts consume `is_milestone_approved(milestone_id)` to release a
tranche or accrue a grant payment.

## Fail-closed evidence handling

If either the agreement or the evidence page cannot be read, the leader must
return the complete fail-closed payload: `present == 0`,
`consistency == "insufficient"`, and the exact reason
`grant agreement or milestone evidence could not be read`. Validators reject a
bare zero mask, a wrong consistency label, a different reason, or a malformed
payload. A readable page with zero evidenced deliverables is still evaluated
normally and becomes `BLOCKED`, not a fabricated review.

## Tests

```bash
python -m pytest tests/direct -q
```

The 16 direct-mode tests mock both web fetches and the LLM call to exercise the
full leader-side state machine: approval, extra deliverables, partial
approval, no required deliverable, late submission, unreadable agreement,
unreadable evidence, contradictory evidence, duplicate IDs, invalid masks and
dates, publisher-only withdrawal, fail-closed validation, listing and policy
stability.

## Live deployment

| Field | Value |
| --- | --- |
| Network | GenLayer Studio |
| Contract | `0xC3A68974608A62F6e33c22c5F8f7B6E6767c8dEF` |
| Deploy tx | `0x699d72fcb9248743f617a6660df15055b2310a09a25aeaafa2195e76489c90b5` |
| Grant | `genlayer-eco-01` |
| Live milestone | `ms-02` |
| Milestone submit tx | `0xa779fecf7e1100fcfd654be09257e59dcfdb3a9f32a7b2065a6a1eec12ec09a9` |
| Assessment tx | `0x42b3c23f384ab74401671536f094759e4ada741c15554c9c8cc1cd07aac79094` |
| Live result | `APPROVED` - code, demo, docs and tests evidenced |
| Masks | `present_mask=15`, `missing_mask=0` |

See `evidence/live.json` for the captured assessment.
