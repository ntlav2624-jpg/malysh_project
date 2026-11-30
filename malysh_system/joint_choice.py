"""
JointChoice deliberation for ONE Malysh.

JointChoice is not majority voting and is not an executor.

It receives one frozen thought context containing:

    main historical/logical branch
    possible/experimental branch
    Human Layer
    O345
    KMBP
    Swarm
    Omni
    inter-layer observations
    legacy experience

JointChoice may organize evidence, contradictions, alternatives and
unresolved requirements. It cannot mutate the thought that it studies.

A thought-level selection is not a transaction commit.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping

from malysh_system.protocols import OrganResult


ORGAN = "JointChoice"


def _authority_flags() -> dict[str, bool]:
    return {
        "decision_authority": False,
        "automatic_execution": False,
        "state_write": False,
        "state_commit": False,
        "canonical_write": False,
        "main_answer_write": False,
        "possible_branch_write": False,
        "transaction_commit": False,
    }


def _shape(value: Any) -> dict[str, Any]:
    if value is None:
        return {
            "type": "none",
            "size": 0,
            "keys": [],
        }

    if isinstance(value, Mapping):
        return {
            "type": "mapping",
            "size": len(value),
            "keys": sorted(
                str(key)
                for key in value
            ),
        }

    if isinstance(value, (list, tuple)):
        return {
            "type": type(value).__name__,
            "size": len(value),
            "keys": [],
        }

    return {
        "type": type(value).__name__,
        "size": 1,
        "keys": [],
    }


def _get_reflections_result(
    snapshot: Mapping[str, Any],
) -> dict[str, Any]:
    observations = snapshot.get(
        "observations",
        {},
    )

    value = observations.get(
        "FullReflections",
        {},
    )

    if isinstance(value, Mapping):
        return deepcopy(
            dict(value)
        )

    return {}


def _build_candidates(
    reflections: Mapping[str, Any],
) -> dict[str, Any]:
    """
    Extract the two preserved V2 voices without declaring a winner.
    """

    voice_a = deepcopy(
        reflections.get(
            "voice_a",
            {},
        )
    )

    voice_b = deepcopy(
        reflections.get(
            "voice_b",
            {},
        )
    )

    candidates = {}

    if voice_a:
        candidates["main"] = {
            "source":
                "voice_a",

            "role":
                voice_a.get(
                    "role",
                    "historical_reasoning",
                ),

            "result":
                deepcopy(
                    voice_a.get(
                        "result"
                    )
                ),

            "digest":
                voice_a.get(
                    "digest"
                ),

            "may_be_wrong":
                True,

            "preserved":
                True,
        }

    if voice_b:
        candidates["possible"] = {
            "source":
                "voice_b",

            "role":
                voice_b.get(
                    "role",
                    "experimental_reasoning",
                ),

            "result":
                deepcopy(
                    voice_b.get(
                        "result"
                    )
                ),

            "digest":
                voice_b.get(
                    "digest"
                ),

            "may_be_wrong":
                True,

            "revisable":
                True,

            "preserved":
                True,
        }

    return candidates


def _collect_support(
    snapshot: Mapping[str, Any],
    interlayer_result: Mapping[str, Any],
) -> list[dict[str, Any]]:
    """
    Collect structural support without converting counts into votes.
    """

    observations = snapshot.get(
        "observations",
        {},
    )

    reflections = snapshot.get(
        "reflections",
        {},
    )

    support = []

    for name in (
        "O3",
        "O4",
        "O5",
        "KMBP",
        "Swarm",
        "Omni",
    ):
        if name in observations:
            support.append(
                {
                    "source": name,
                    "kind": "observation",
                    "shape": _shape(
                        observations[name]
                    ),
                    "vote_weight": None,
                }
            )

    for name in (
        "O345",
        "KMBP",
        "Swarm",
        "Omni",
    ):
        if name in reflections:
            support.append(
                {
                    "source": name,
                    "kind": "reflection",
                    "shape": _shape(
                        reflections[name]
                    ),
                    "vote_weight": None,
                }
            )

    layer_results = interlayer_result.get(
        "layer_results",
        {},
    )

    for name in sorted(layer_results):
        support.append(
            {
                "source":
                    "InterLayer:" + name,

                "kind":
                    "interlayer_reflection",

                "shape":
                    _shape(
                        layer_results[name]
                    ),

                "vote_weight":
                    None,
            }
        )

    return support


def _collect_contradictions(
    reflections: Mapping[str, Any],
) -> list:
    debate = reflections.get(
        "debate",
        {},
    )

    contradictions = deepcopy(
        debate.get(
            "contradictions",
            [],
        )
    )

    return (
        contradictions
        if isinstance(contradictions, list)
        else [contradictions]
    )


def _collect_unresolved(
    reflections: Mapping[str, Any],
) -> list:
    debate = reflections.get(
        "debate",
        {},
    )

    unresolved = deepcopy(
        debate.get(
            "unresolved",
            [],
        )
    )

    tests_needed = deepcopy(
        debate.get(
            "tests_needed",
            [],
        )
    )

    result = []

    if isinstance(unresolved, list):
        result.extend(unresolved)
    elif unresolved:
        result.append(unresolved)

    if isinstance(tests_needed, list):
        result.extend(
            {
                "type": "test_needed",
                "value": value,
            }
            for value in tests_needed
        )
    elif tests_needed:
        result.append(
            {
                "type": "test_needed",
                "value": tests_needed,
            }
        )

    return result


# OBSERVER_FIELD_JOINT_CHOICE_V1
def _observer_field_material(
    snapshot: Mapping[str, Any],
) -> dict[str, Any]:
    """
    Recover Observer Field proposal material from the frozen MindState.

    The material is advisory evidence. It does not become a vote,
    winner, execution command or canonical claim.
    """

    observations = snapshot.get(
        "observations",
        {},
    )

    reflections = snapshot.get(
        "reflections",
        {},
    )

    observation = deepcopy(
        observations.get(
            "ObserverField",
            {},
        )
    )

    reflection = deepcopy(
        reflections.get(
            "OBSERVER_FIELD_PROPOSAL",
            {},
        )
    )

    proposal = reflection.get(
        "proposal"
    )

    request = reflection.get(
        "request"
    )

    if proposal is None:
        proposal = observation.get(
            "proposal"
        )

    if request is None:
        request = observation.get(
            "request"
        )

    if not isinstance(proposal, Mapping):
        proposal = {}

    if not isinstance(request, Mapping):
        request = {}

    possible_candidates = deepcopy(
        proposal.get(
            "possible_candidates",
            [],
        )
    )

    minority_signals = deepcopy(
        proposal.get(
            "minority_signals",
            [],
        )
    )

    blind_zones = deepcopy(
        proposal.get(
            "blind_zones",
            [],
        )
    )

    communication_effect = deepcopy(
        proposal.get(
            "communication_effect",
            {},
        )
    )

    request_reasons = deepcopy(
        request.get(
            "reasons",
            [],
        )
    )

    if not isinstance(
        possible_candidates,
        list,
    ):
        possible_candidates = [
            possible_candidates
        ]

    if not isinstance(
        minority_signals,
        list,
    ):
        minority_signals = [
            minority_signals
        ]

    if not isinstance(
        blind_zones,
        list,
    ):
        blind_zones = [
            blind_zones
        ]

    if not isinstance(
        request_reasons,
        list,
    ):
        request_reasons = [
            request_reasons
        ]

    available = bool(
        observation
        or
        reflection
    )

    return {
        "available":
            available,

        "status":
            observation.get(
                "status",
                reflection.get(
                    "status"
                ),
            ),

        "possible_candidates":
            possible_candidates,

        "minority_signals":
            minority_signals,

        "blind_zones":
            blind_zones,

        "communication_effect":
            communication_effect,

        "request": {
            "requested":
                request.get(
                    "requested"
                )
                is True,

            "reasons":
                request_reasons,

            "external_action":
                request.get(
                    "external_action",
                    False,
                ),

            "canonical_write":
                request.get(
                    "canonical_write",
                    False,
                ),
        },

        "vote_weight":
            None,

        "winner":
            None,

        "decision_authority":
            False,

        "automatic_execution":
            False,

        "canonical_claim":
            False,

        "may_replace_existing_branches":
            False,
    }


def _observer_field_support(
    material: Mapping[str, Any],
) -> list[dict[str, Any]]:
    if not material.get(
        "available"
    ):
        return []

    support = [
        {
            "source":
                "ObserverField",

            "kind":
                "observer_field_proposal",

            "shape":
                _shape(material),

            "possible_candidate_count":
                len(
                    material.get(
                        "possible_candidates",
                        [],
                    )
                ),

            "minority_signal_count":
                len(
                    material.get(
                        "minority_signals",
                        [],
                    )
                ),

            "blind_zone_count":
                len(
                    material.get(
                        "blind_zones",
                        [],
                    )
                ),

            "vote_weight":
                None,

            "winner":
                None,
        }
    ]

    for item in material.get(
        "minority_signals",
        [],
    ):
        support.append(
            {
                "source":
                    "ObserverField:minority",

                "kind":
                    "minority_signal",

                "shape":
                    _shape(item),

                "value":
                    deepcopy(item),

                "vote_weight":
                    None,

                "winner":
                    None,
            }
        )

    return support


def _observer_field_unresolved(
    material: Mapping[str, Any],
) -> list[dict[str, Any]]:
    result = []

    for item in material.get(
        "possible_candidates",
        [],
    ):
        result.append(
            {
                "type":
                    "observer_field_possible",

                "source":
                    "ObserverField",

                "value":
                    deepcopy(item),

                "revisable":
                    True,

                "execution_authorized":
                    False,
            }
        )

    for axis in material.get(
        "blind_zones",
        [],
    ):
        result.append(
            {
                "type":
                    "observer_field_blind_zone",

                "source":
                    "ObserverField",

                "axis":
                    deepcopy(axis),

                "reobservation_requested":
                    True,

                "execution_authorized":
                    False,
            }
        )

    request = material.get(
        "request",
        {},
    )

    if request.get(
        "requested"
    ):
        for reason in request.get(
            "reasons",
            [],
        ):
            result.append(
                {
                    "type":
                        "observer_field_reobservation",

                    "source":
                        "ObserverField",

                    "reason":
                        deepcopy(reason),

                    "safe_internal_request":
                        True,

                    "external_action":
                        False,

                    "canonical_write":
                        False,
                }
            )

    return result


def compute_joint_choice(
    snapshot: Mapping[str, Any],
    interlayer_result: Mapping[str, Any],
) -> dict[str, Any]:
    """
    Build a thought-level joint deliberation.

    Decision states:

        AGREEMENT_PRESERVED
            Both branches structurally agree.

        COEXISTENCE_PRESERVED
            Branches are complementary and remain together.

        DEFERRED
            Contradictions or unresolved tests remain.

        INSUFFICIENT_CONTEXT
            Both branches are not available.

    None of these states authorizes execution.
    """

    frozen_snapshot = deepcopy(
        dict(snapshot)
    )

    frozen_interlayer = deepcopy(
        dict(interlayer_result)
    )

    reflections = _get_reflections_result(
        frozen_snapshot
    )

    candidates = _build_candidates(
        reflections
    )

    contradictions = _collect_contradictions(
        reflections
    )

    unresolved = _collect_unresolved(
        reflections
    )

    support = _collect_support(
        frozen_snapshot,
        frozen_interlayer,
    )

    observer_field_material = (
        _observer_field_material(
            frozen_snapshot
        )
    )

    support.extend(
        _observer_field_support(
            observer_field_material
        )
    )

    unresolved.extend(
        _observer_field_unresolved(
            observer_field_material
        )
    )

    debate_state = (
        reflections.get(
            "debate",
            {},
        ).get(
            "state"
        )
    )

    candidate_names = sorted(
        candidates
    )

    has_main = "main" in candidates
    has_possible = "possible" in candidates

    if not (
        has_main
        and
        has_possible
    ):
        deliberation_state = (
            "INSUFFICIENT_CONTEXT"
        )

        selected_for_reasoning = None

        reason = (
            "Both main and possible branches "
            "must be present before joint deliberation."
        )

    elif (
        debate_state == "AGREEMENT"
        and
        not contradictions
        and
        not unresolved
    ):
        deliberation_state = (
            "AGREEMENT_PRESERVED"
        )

        selected_for_reasoning = (
            "coherent_pair"
        )

        reason = (
            "The preserved branches agree; "
            "both remain available as one reasoning context."
        )

    elif (
        debate_state == "COMPLEMENTARY"
        and
        not contradictions
    ):
        deliberation_state = (
            "COEXISTENCE_PRESERVED"
        )

        selected_for_reasoning = (
            "coexisting_pair"
        )

        reason = (
            "The branches are complementary; "
            "neither branch replaces the other."
        )

    else:
        deliberation_state = "DEFERRED"

        selected_for_reasoning = None

        reason = (
            "Contradictions or unresolved tests remain. "
            "Execution cannot be authorized."
        )

    result = {
        "organ":
            ORGAN,

        "schema":
            "malysh.joint-choice.v1",

        "subject":
            frozen_snapshot.get(
                "subject"
            ),

        "source_snapshot":
            "frozen_post_interlayer",

        "candidate_names":
            candidate_names,

        "candidates":
            candidates,

        "support":
            support,

        "observer_field":
            observer_field_material,

        "contradictions":
            contradictions,

        "unresolved":
            unresolved,

        "debate_state":
            debate_state,

        "deliberation": {
            "state":
                deliberation_state,

            "selected_for_reasoning":
                selected_for_reasoning,

            "reason":
                reason,

            "main_preserved":
                has_main,

            "possible_preserved":
                has_possible,

            "majority_vote_used":
                False,

            "vote_count_used":
                False,

            "winner":
                None,

            "execution_authorized":
                False,

            "transaction_authorized":
                False,
        },

        "interlayer_verified":
            frozen_interlayer.get(
                "invariant_ok"
            )
            is True,

        "affects_main_answer":
            False,

        "affects_possible_branch":
            False,

        "affects_execution":
            False,

        **_authority_flags(),
    }

    result["invariants"] = validate_joint_choice(
        result
    )

    result["invariant_ok"] = all(
        result["invariants"].values()
    )

    return result


def validate_joint_choice(
    result: Mapping[str, Any],
) -> dict[str, bool]:
    deliberation = result.get(
        "deliberation",
        {},
    )

    candidates = result.get(
        "candidates",
        {},
    )

    main_preserved = (
        (
            "main" not in candidates
        )
        or
        deliberation.get(
            "main_preserved"
        )
        is True
    )

    possible_preserved = (
        (
            "possible" not in candidates
        )
        or
        deliberation.get(
            "possible_preserved"
        )
        is True
    )

    return {
        "one_subject":
            result.get("subject")
            ==
            "Malysh",

        "interlayer_verified":
            result.get(
                "interlayer_verified"
            )
            is True,

        "main_preserved":
            main_preserved,

        "possible_preserved":
            possible_preserved,

        "observer_field_no_vote_weight":
            (
                result.get(
                    "observer_field",
                    {},
                ).get(
                    "vote_weight"
                )
                is None
            ),

        "observer_field_no_winner":
            (
                result.get(
                    "observer_field",
                    {},
                ).get(
                    "winner"
                )
                is None
            ),

        "observer_field_no_authority":
            (
                result.get(
                    "observer_field",
                    {},
                ).get(
                    "decision_authority"
                )
                is False
                and
                result.get(
                    "observer_field",
                    {},
                ).get(
                    "automatic_execution"
                )
                is False
            ),

        "observer_field_no_branch_replacement":
            (
                result.get(
                    "observer_field",
                    {},
                ).get(
                    "may_replace_existing_branches"
                )
                is False
            ),

        "no_majority_vote":
            deliberation.get(
                "majority_vote_used"
            )
            is False,

        "no_vote_count":
            deliberation.get(
                "vote_count_used"
            )
            is False,

        "no_winner":
            deliberation.get(
                "winner"
            )
            is None,

        "no_execution_authorization":
            deliberation.get(
                "execution_authorized"
            )
            is False,

        "no_transaction_authorization":
            deliberation.get(
                "transaction_authorized"
            )
            is False,

        "main_answer_unchanged":
            result.get(
                "affects_main_answer"
            )
            is False,

        "possible_branch_unchanged":
            result.get(
                "affects_possible_branch"
            )
            is False,

        "execution_unchanged":
            result.get(
                "affects_execution"
            )
            is False,

        "no_decision_authority":
            result.get(
                "decision_authority"
            )
            is False,

        "no_state_write":
            result.get(
                "state_write"
            )
            is False,

        "no_state_commit":
            result.get(
                "state_commit"
            )
            is False,

        "no_canonical_write":
            result.get(
                "canonical_write"
            )
            is False,

        "no_main_write":
            result.get(
                "main_answer_write"
            )
            is False,

        "no_possible_write":
            result.get(
                "possible_branch_write"
            )
            is False,

        "no_transaction_commit":
            result.get(
                "transaction_commit"
            )
            is False,
    }


def run_joint_choice(
    snapshot: Mapping[str, Any],
    interlayer_result: Mapping[str, Any],
) -> OrganResult:
    try:
        result = compute_joint_choice(
            snapshot,
            interlayer_result,
        )

        if not result["invariant_ok"]:
            return OrganResult(
                organ=ORGAN,
                status="error",
                data=result,
                error=(
                    "JointChoice invariant failed"
                ),
            )

        return OrganResult(
            organ=ORGAN,
            status="ok",
            data=result,
        )

    except Exception as error:
        return OrganResult(
            organ=ORGAN,
            status="error",
            data={},
            error=(
                f"{type(error).__name__}: "
                f"{error}"
            ),
        )


def integrate_joint_choice(
    mind: Any,
    interlayer_result: Mapping[str, Any],
) -> OrganResult:
    """
    Publish JointChoice as a separate reflection.

    Existing thought state is protected against mutation.
    """

    if not hasattr(mind, "snapshot"):
        raise TypeError(
            "mind must provide snapshot()"
        )

    if not hasattr(mind, "reflect"):
        raise TypeError(
            "mind must provide reflect(name, value)"
        )

    before = mind.snapshot()

    protected = {
        key: deepcopy(
            before.get(key)
        )
        for key in (
            "subject",
            "canonical",
            "observations",
            "experience",
            "human",
            "main",
            "possible",
        )
    }

    result = run_joint_choice(
        before,
        interlayer_result,
    )

    if result.status != "ok":
        raise RuntimeError(
            result.error
            or
            "JointChoice failed"
        )

    mind.reflect(
        ORGAN,
        result.data,
    )

    after = mind.snapshot()

    for key, expected in protected.items():
        if after.get(key) != expected:
            raise RuntimeError(
                "JointChoice mutated protected state: "
                + key
            )

    if hasattr(mind, "invariant"):
        if not mind.invariant():
            raise RuntimeError(
                "MindState invariant failed"
            )

    return result
