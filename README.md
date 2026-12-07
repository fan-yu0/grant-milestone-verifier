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

## Deliverable policy (`grant-milestone-v2`)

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

## Trusted submission date

`submit_milestone` accepts a `submitted_on` date only when it matches the
transaction's trusted UTC date. A caller cannot backdate a post-deadline
submission by supplying an earlier date: the contract reverts before storing
the milestone. The trusted date comes from the GenLayer message context, not
from the grantee's input, and `assess` compares that stored date with the
grant's due date.

## Contract interface

| Function | Type | Notes |
| --- | --- | --- |
| `register_grant(grant_id, program, grantee, agreement_url, required_mask, due_date)` | write | Validates IDs, HTTPS agreement URL, 1..31 mask, real calendar date |
| `submit_milestone(milestone_id, grant_id, title, evidence_url, submitted_on)` | write | Permissionless evidence submission; `submitted_on` must equal the trusted transaction date |
| `assess(milestone_id)` | write | Permissionless re-assessment; runs the consensus read |
| `withdraw_milestone(milestone_id)` | write | Grant publisher only |
| `withdraw_grant(grant_id)` | write | Grant publisher only |
| `get_grant(grant_id)` | view | Grant terms and required bits |
| `get_milestone(milestone_id)` | view | Decision, present/missing masks, consistency, reasoning |
| `is_milestone_approved(milestone_id)` | view | Boolean release signal; false once the parent grant is withdrawn |
| `list_by_grant(grant_id)` | view | Milestone ids for a grant |
| `policy_meta()` | view | Frozen bits and decision values |

Other contracts consume `is_milestone_approved(milestone_id)` to release a
tranche or accrue a grant payment. The signal is live: withdrawing the parent
grant invalidates every previously approved milestone for that grant, even
though the historical decision record remains available for audit.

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

The 18 direct-mode tests mock both web fetches and the LLM call to exercise the
full leader-side state machine: approval, extra deliverables, partial
approval, no required deliverable, late submission, unreadable agreement,
unreadable evidence, contradictory evidence, duplicate IDs, invalid masks and
dates, publisher-only withdrawal, a backdated post-deadline submission,
withdrawal invalidating an existing approval, fail-closed validation, listing
and policy stability.

## Live deployment

| Field | Value |
| --- | --- |
| Network | GenLayer Studio |
| Contract | `0x0Ae2D735c224B5B6827FC690B22469182006C5c9` |
| Deploy tx | `0xe3533a08a19dc757a0250d1795e4f64b65cea4475ac04faf6129ca1246efea6f` |
| Grant | `genlayer-eco-v2` |
| Grant registration tx | `0x12e53ffb923ad95ca29b77c1ab376427a5e29db8cbeab4ad1f9495e463b0f7f4` |
| Live milestone | `ms-v2` |
| Milestone submit tx | `0xf9f963e31707ced5214808eb0853ed9145fd82706d3c7701d2f92918f6664353` |
| Assessment tx | `0xd7f44dbee41e12dae29748ba0256e2983210b90edb39c023e7c640b94635ee47` |
| Withdrawal tx | `0x70e3eaaa8fa8bc76b1568e7d0400aa495b4870c2deb5c557a4b022791565eb85` |
| Live decision | `APPROVED` - code, demo, docs and tests evidenced |
| Masks | `present_mask=15`, `missing_mask=0` |
| Release check | `is_milestone_approved` was `true` before withdrawal and `false` after |

The live scenario deliberately withdraws the parent grant after approval. The
milestone decision remains `APPROVED` for audit, while the release signal
flips to `false`. See `evidence/live.json` for the captured reads and
transactions.
