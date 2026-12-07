import json
import sys


GRANT = "genlayer-eco-01"
MILESTONE = "ms-01"
AGREEMENT_URL = "https://program.example.org/grants/genlayer-eco-01"
EVIDENCE_URL = "https://grantee.example.org/milestones/ms-01"
DUE = "2026-12-31"
SUBMITTED = "2026-12-15"

AGREEMENT = (
    "GenLayer Ecosystem Grant G-1. Grantee: Acme Labs. "
    "Required deliverables: a working code repository, a public demo, "
    "documentation, and a test suite. Due 2026-12-31."
)

EVIDENCE = (
    "Milestone 1 report. Code: https://github.com/acme/agent-x. "
    "Demo: https://agent-x.example.com. Docs: https://docs.agent-x.example.com. "
    "Tests: 24 passing in CI. Adoption: 120 weekly active users."
)


def _mock(vm, agreement=AGREEMENT, evidence=EVIDENCE, finding=None):
    vm.mock_web(
        r".*program\.example\.org/grants/genlayer-eco-01.*",
        {"status": 200, "body": agreement},
    )
    vm.mock_web(
        r".*grantee\.example\.org/milestones/ms-01.*",
        {"status": 200, "body": evidence},
    )
    if finding is not None:
        vm.mock_llm(r".*GRANT MILESTONE REVIEW.*", json.dumps(finding))


def _finding(present=15, consistency="consistent", reasoning="All deliverables linked."):
    return {
        "present": present,
        "consistency": consistency,
        "reasoning": reasoning,
    }


def _register(contract, vm, publisher, mask=15, due=DUE):
    vm.sender = publisher
    contract.register_grant(
        GRANT,
        "GenLayer Ecosystem Grants",
        "Acme Labs",
        AGREEMENT_URL,
        mask,
        due,
    )


def _warp(vm, date):
    timestamp = date + "T12:00:00Z"
    vm.warp(timestamp)
    gl = sys.modules.get("genlayer.gl")
    if gl is not None and hasattr(gl, "message_raw"):
        gl.message_raw["datetime"] = timestamp


def _submit(
    contract,
    vm,
    submitter,
    submitted=SUBMITTED,
    evidence_url=EVIDENCE_URL,
    warp=True,
):
    if warp:
        _warp(vm, submitted)
    vm.sender = submitter
    contract.submit_milestone(
        MILESTONE,
        GRANT,
        "Milestone 1: agent runtime",
        evidence_url,
        submitted,
    )


def test_all_required_deliverables_are_approved(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _submit(contract, direct_vm, direct_bob)
    _mock(direct_vm, finding=_finding(present=15))

    contract.assess(MILESTONE)

    result = contract.get_milestone(MILESTONE)
    assert result["state"] == 1
    assert result["decision"] == 1
    assert result["present_mask"] == 15
    assert result["missing_mask"] == 0
    assert result["consistency"] == "consistent"
    assert contract.is_milestone_approved(MILESTONE) is True


def test_extra_deliverables_do_not_block_approval(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice, mask=15)
    _submit(contract, direct_vm, direct_bob)
    _mock(direct_vm, finding=_finding(present=31))

    contract.assess(MILESTONE)

    result = contract.get_milestone(MILESTONE)
    assert result["decision"] == 1
    assert result["missing_mask"] == 0


def test_missing_tests_is_partial(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice, mask=15)
    _submit(contract, direct_vm, direct_bob)
    _mock(direct_vm, finding=_finding(present=7))

    contract.assess(MILESTONE)

    result = contract.get_milestone(MILESTONE)
    assert result["decision"] == 2
    assert result["present_mask"] == 7
    assert result["missing_mask"] == 8
    assert "tests" in result["missing"]
    assert contract.is_milestone_approved(MILESTONE) is False


def test_no_required_deliverable_is_blocked(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice, mask=15)
    _submit(contract, direct_vm, direct_bob)
    _mock(direct_vm, finding=_finding(present=16))

    contract.assess(MILESTONE)

    result = contract.get_milestone(MILESTONE)
    assert result["decision"] == 3
    assert result["missing_mask"] == 15
    assert "no required deliverable" in result["reasoning"]


def test_late_submission_is_blocked(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _submit(contract, direct_vm, direct_bob, submitted="2027-01-01")
    _mock(direct_vm, finding=_finding(present=15))

    contract.assess(MILESTONE)

    result = contract.get_milestone(MILESTONE)
    assert result["decision"] == 3
    assert "due date" in result["reasoning"]


def test_backdated_submission_is_rejected(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _warp(direct_vm, "2027-01-01")
    try:
        _submit(contract, direct_vm, direct_bob, submitted=SUBMITTED, warp=False)
        raised = False
    except Exception:
        raised = True
    assert raised is True


def test_unreadable_agreement_needs_review(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _submit(contract, direct_vm, direct_bob)
    _mock(direct_vm, agreement="")

    contract.assess(MILESTONE)

    result = contract.get_milestone(MILESTONE)
    assert result["decision"] == 4
    assert result["consistency"] == "insufficient"
    assert result["present_mask"] == 0


def test_unreadable_evidence_needs_review(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _submit(contract, direct_vm, direct_bob)
    _mock(direct_vm, evidence="")

    contract.assess(MILESTONE)

    result = contract.get_milestone(MILESTONE)
    assert result["decision"] == 4
    assert result["consistency"] == "insufficient"


def test_conflicting_evidence_needs_review(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _submit(contract, direct_vm, direct_bob)
    _mock(direct_vm, finding=_finding(present=15, consistency="conflicting"))

    contract.assess(MILESTONE)

    result = contract.get_milestone(MILESTONE)
    assert result["decision"] == 4
    assert result["consistency"] == "conflicting"


def test_duplicate_milestone_is_rejected(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _submit(contract, direct_vm, direct_bob)
    try:
        _submit(contract, direct_vm, direct_bob)
        raised = False
    except Exception:
        raised = True
    assert raised is True


def test_invalid_required_mask_is_rejected(
    direct_vm, direct_deploy, direct_alice
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    direct_vm.sender = direct_alice
    try:
        contract.register_grant(
            GRANT,
            "GenLayer Ecosystem Grants",
            "Acme Labs",
            AGREEMENT_URL,
            0,
            DUE,
        )
        raised = False
    except Exception:
        raised = True
    assert raised is True


def test_invalid_due_date_is_rejected(
    direct_vm, direct_deploy, direct_alice
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    direct_vm.sender = direct_alice
    try:
        contract.register_grant(
            GRANT,
            "GenLayer Ecosystem Grants",
            "Acme Labs",
            AGREEMENT_URL,
            15,
            "2026-02-30",
        )
        raised = False
    except Exception:
        raised = True
    assert raised is True


def test_only_grant_publisher_can_withdraw_milestone(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _submit(contract, direct_vm, direct_bob)
    direct_vm.sender = direct_bob
    try:
        contract.withdraw_milestone(MILESTONE)
        raised = False
    except Exception:
        raised = True
    assert raised is True


def test_fail_closed_leader_requires_the_exact_payload(direct_deploy):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    good = {
        "present": 0,
        "consistency": "insufficient",
        "reasoning": "grant agreement or milestone evidence could not be read",
    }
    assert contract._is_fail_closed(good) is True
    assert contract._is_fail_closed(
        {"present": 1, "consistency": "insufficient", "reasoning": good["reasoning"]}
    ) is False
    assert contract._is_fail_closed(
        {"present": 0, "consistency": "consistent", "reasoning": good["reasoning"]}
    ) is False
    assert contract._is_fail_closed(
        {"present": 0, "consistency": "insufficient", "reasoning": "short"}
    ) is False
    assert contract._is_fail_closed("garbage") is False


def test_list_by_grant_returns_only_its_milestones(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _submit(contract, direct_vm, direct_bob)

    assert contract.list_by_grant(GRANT) == [MILESTONE]
    assert contract.list_by_grant("other-grant") == []


def test_policy_meta_is_stable(direct_deploy):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    p = contract.policy_meta()
    assert p["policy_version"] == "grant-milestone-v2"
    assert p["approved"] == 1
    assert p["partial"] == 2
    assert p["blocked"] == 3
    assert p["review_required"] == 4
    assert p["code"] == 1
    assert p["demo"] == 2
    assert p["docs"] == 4
    assert p["tests"] == 8
    assert p["adoption"] == 16
    assert p["all_deliverables"] == 31


def test_withdrawn_grant_rejects_new_milestones(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    direct_vm.sender = direct_alice
    contract.withdraw_grant(GRANT)
    try:
        _submit(contract, direct_vm, direct_bob)
        raised = False
    except Exception:
        raised = True
    assert raised is True


def test_withdrawn_grant_invalidates_existing_approval(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/grant_milestone_verifier.py")
    _register(contract, direct_vm, direct_alice)
    _submit(contract, direct_vm, direct_bob)
    _mock(direct_vm, finding=_finding(present=15))

    contract.assess(MILESTONE)
    assert contract.is_milestone_approved(MILESTONE) is True

    direct_vm.sender = direct_alice
    contract.withdraw_grant(GRANT)

    assert contract.get_grant(GRANT)["state"] == 2
    assert contract.is_milestone_approved(MILESTONE) is False
