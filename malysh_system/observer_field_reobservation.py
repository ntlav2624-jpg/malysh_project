#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Bounded internal re-observation for Observer Field.

The organ may execute exactly one additional internal observation pass
when JointChoice preserves a safe re-observation request.

It cannot:
- execute external actions;
- select a winner;
- overwrite Human Layer branches;
- modify canonical state;
- perform more than one additional pass.
"""

from copy import deepcopy
from collections.abc import Mapping, Sequence

from malysh_system.observer_field_adapter import (
    observe_context,
)


SCHEMA = "malysh.observer-field.reobservation.v1"

AUTHORITY = {
    "decision_authority": False,
    "automatic_execution": False,
    "external_action": False,
    "state_write": False,
    "state_commit": False,
    "canonical_write": False,
    "human_layer_write": False,
    "branch_replacement": False,
}


def _result(
    status,
    first=None,
    second=None,
    comparison=None,
    reasons=None,
    error=None,
):
    return {
        "schema": SCHEMA,
        "status": status,
        "passes_used": (
            1
            if second is not None
            else 0
        ),
        "max_additional_passes": 1,
        "first": first,
        "second": second,
        "comparison": comparison,
        "reasons": list(reasons or []),
        "error": error,
        "winner": None,
        **AUTHORITY,
    }


def _numeric_vector(value, name):
    if (
        not isinstance(value, Sequence)
        or isinstance(
            value,
            (str, bytes, bytearray),
        )
    ):
        raise ValueError(
            f"{name} must be a numeric sequence"
        )

    vector = [
        float(item)
        for item in value
    ]

    if not vector:
        raise ValueError(
            f"{name} must not be empty"
        )

    return vector


def _l1(left, right):
    if len(left) != len(right):
        raise ValueError(
            "centroid dimension mismatch"
        )

    return sum(
        abs(a - b)
        for a, b in zip(left, right)
    )


def _extract_request(joint_choice):
    if not isinstance(
        joint_choice,
        Mapping,
    ):
        raise ValueError(
            "joint_choice must be a mapping"
        )

    unresolved = joint_choice.get(
        "unresolved",
        [],
    )

    if not isinstance(unresolved, list):
        unresolved = [unresolved]

    reasons = []

    for item in unresolved:
        if not isinstance(item, Mapping):
            continue

        if (
            item.get("type")
            ==
            "observer_field_reobservation"
        ):
            reason = item.get("reason")

            if (
                reason
                and
                reason not in reasons
            ):
                reasons.append(reason)

    return reasons


def _minority_vector(
    proposal,
    dimension,
):
    signals = proposal.get(
        "minority_signals",
        [],
    )

    vectors = []

    for signal in signals:
        if not isinstance(signal, Mapping):
            continue

        centroid = signal.get(
            "centroid"
        )

        if not isinstance(
            centroid,
            Sequence,
        ):
            continue

        vector = [
            float(value)
            for value in centroid
        ]

        if len(vector) == dimension:
            vectors.append(vector)

    if not vectors:
        return [
            0.0
            for _ in range(dimension)
        ]

    return [
        sum(vector[axis] for vector in vectors)
        / len(vectors)
        for axis in range(dimension)
    ]


def _second_salience(
    context,
    first,
    reasons,
):
    state = _numeric_vector(
        context.get("state"),
        "state",
    )

    dimension = len(state)

    original = _numeric_vector(
        context.get(
            "external_salience",
            [0.0] * dimension,
        ),
        "external_salience",
    )

    if len(original) != dimension:
        raise ValueError(
            "external_salience dimension mismatch"
        )

    proposal = first.get(
        "proposal",
        {},
    )

    if not isinstance(proposal, Mapping):
        proposal = {}

    updated = list(original)

    if "inspect_blind_zones" in reasons:
        for axis in proposal.get(
            "blind_zones",
            [],
        ):
            if (
                isinstance(axis, int)
                and
                0 <= axis < dimension
            ):
                updated[axis] += 1.0

    if (
        "preserve_and_recheck_minority_signals"
        in reasons
    ):
        minority = _minority_vector(
            proposal,
            dimension,
        )

        for axis in range(dimension):
            updated[axis] += minority[axis]

    return updated


def run_bounded_reobservation(
    context,
    first_result,
    joint_choice,
    *,
    observer_count=100,
    seed=346,
    bandwidth=0.08,
):
    """
    Execute zero or one additional internal Observer Field pass.
    """

    try:
        local_context = deepcopy(context)
        local_first = deepcopy(first_result)
        local_joint = deepcopy(joint_choice)

        if not isinstance(
            local_context,
            Mapping,
        ):
            raise ValueError(
                "context must be a mapping"
            )

        if not isinstance(
            local_first,
            Mapping,
        ):
            raise ValueError(
                "first_result must be a mapping"
            )

        if (
            local_first.get("status")
            != "ok"
        ):
            return _result(
                "not_available",
                first=local_first,
                reasons=[],
            )

        reasons = _extract_request(
            local_joint
        )

        if not reasons:
            return _result(
                "not_requested",
                first=local_first,
                reasons=[],
            )

        second_context = deepcopy(
            local_context
        )

        second_context[
            "external_salience"
        ] = _second_salience(
            local_context,
            local_first,
            reasons,
        )

        second = observe_context(
            second_context,
            observer_count=observer_count,
            seed=seed,
            bandwidth=bandwidth,
            enabled=True,
        )

        if second.get("status") != "ok":
            return _result(
                "degraded",
                first=local_first,
                second=second,
                reasons=reasons,
                error={
                    "type":
                        "SecondPassFailure",

                    "message":
                        str(
                            second.get("error")
                        ),
                },
            )

        first_center = list(
            local_first["report"][
                "independent"
            ]["centroid"]
        )

        second_center = list(
            second["report"][
                "independent"
            ]["centroid"]
        )

        comparison = {
            "independent_centroid_l1":
                _l1(
                    first_center,
                    second_center,
                ),

            "first_independent_centroid":
                first_center,

            "second_independent_centroid":
                second_center,

            "first_social_drift":
                local_first["report"][
                    "effects"
                ]["social_l1_drift"],

            "second_social_drift":
                second["report"][
                    "effects"
                ]["social_l1_drift"],

            "first_minority_count":
                len(
                    local_first["proposal"][
                        "minority_signals"
                    ]
                ),

            "second_minority_count":
                len(
                    second["proposal"][
                        "minority_signals"
                    ]
                ),

            "field_changed":
                (
                    first_center
                    !=
                    second_center
                ),

            "winner":
                None,

            "execution_authorized":
                False,

            "canonical_write":
                False,
        }

        return _result(
            "completed",
            first=local_first,
            second=second,
            comparison=comparison,
            reasons=reasons,
        )

    except Exception as error:
        return _result(
            "degraded",
            first=deepcopy(first_result),
            reasons=[],
            error={
                "type":
                    type(error).__name__,

                "message":
                    str(error),
            },
        )
