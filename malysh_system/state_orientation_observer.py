#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Passive State Orientation and Observer Layer.

Purpose
-------
Represent several views of one complete state without treating any
single projection as the complete state.

The observer separates:

    even content
    odd orientation
    boundary conditions
    observer reference
    reader history
    source projections
    functional evidence

Safety contract
---------------
This module:

    - has no decision authority;
    - performs no automatic execution;
    - performs no canonical state write;
    - performs no state commit;
    - does not replace existing logic;
    - does not select a winning branch;
    - does not mutate the supplied cycle result.

This is an observer, not an executor.
"""

from __future__ import annotations

import hashlib
import json

from copy import deepcopy
from numbers import Real
from typing import Any, Mapping, Sequence


SCHEMA = "malysh.state-orientation-observer.v1"

BRANCH_KEYS = (
    "primary",
    "possible",
    "negative",
    "unresolved",
)

PROTECTED_SEQUENCES = (
    str,
    bytes,
    bytearray,
)


def stable_json(value: Any) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )


def digest(value: Any) -> str:
    return hashlib.sha256(
        stable_json(value).encode("utf-8")
    ).hexdigest()


def is_numeric(value: Any) -> bool:
    return (
        isinstance(value, Real)
        and not isinstance(value, bool)
    )


def decompose_pair(
    left: Any,
    right: Any,
) -> dict[str, Any]:
    """
    Recursively decompose two views under endpoint exchange.

    Numeric values:

        even = (left + right) / 2
        odd  = (right - left) / 2

    Under exchange:

        even -> even
        odd  -> -odd
    """

    if (
        is_numeric(left)
        and is_numeric(right)
    ):
        left_value = float(left)
        right_value = float(right)

        odd = (
            right_value
            - left_value
        ) / 2.0

        return {
            "kind": "numeric",
            "even": (
                left_value
                + right_value
            ) / 2.0,
            "odd": odd,
            "odd_squared": odd * odd,
        }

    if (
        isinstance(left, Mapping)
        and isinstance(right, Mapping)
    ):
        left_keys = set(left)
        right_keys = set(right)

        shared = sorted(
            left_keys & right_keys,
            key=str,
        )

        left_only = sorted(
            left_keys - right_keys,
            key=str,
        )

        right_only = sorted(
            right_keys - left_keys,
            key=str,
        )

        return {
            "kind": "mapping",

            "shared": {
                str(key): decompose_pair(
                    left[key],
                    right[key],
                )
                for key in shared
            },

            "left_only": {
                str(key): deepcopy(
                    left[key]
                )
                for key in left_only
            },

            "right_only": {
                str(key): deepcopy(
                    right[key]
                )
                for key in right_only
            },
        }

    if (
        isinstance(left, Sequence)
        and isinstance(right, Sequence)
        and not isinstance(
            left,
            PROTECTED_SEQUENCES,
        )
        and not isinstance(
            right,
            PROTECTED_SEQUENCES,
        )
        and len(left) == len(right)
    ):
        return {
            "kind": "sequence",

            "items": [
                decompose_pair(
                    left_item,
                    right_item,
                )
                for left_item, right_item
                in zip(left, right)
            ],
        }

    if left == right:
        return {
            "kind": "symbolic_invariant",
            "even": deepcopy(left),
            "odd": None,
        }

    return {
        "kind": "symbolic_oriented_pair",

        "unordered": sorted([
            repr(left),
            repr(right),
        ]),

        "left": deepcopy(left),
        "right": deepcopy(right),
    }


def neighbor_context(
    previous: Sequence[Real],
    following: Sequence[Real],
) -> dict[str, Any]:
    """
    Build even, odd and odd-squared neighbor channels.

    The vectors must use one fixed coordinate basis.
    """

    if len(previous) != len(following):
        raise ValueError(
            "neighbor channels require equal dimensions"
        )

    even: list[float] = []
    odd: list[float] = []
    odd_squared: list[float] = []

    for left, right in zip(
        previous,
        following,
    ):
        if (
            not is_numeric(left)
            or not is_numeric(right)
        ):
            raise TypeError(
                "neighbor channels require numeric values"
            )

        left_value = float(left)
        right_value = float(right)

        delta = (
            right_value
            - left_value
        ) / 2.0

        even.append(
            (
                left_value
                + right_value
            ) / 2.0
        )

        odd.append(delta)
        odd_squared.append(
            delta * delta
        )

    return {
        "even": even,
        "odd": odd,
        "odd_squared": odd_squared,

        "laws": {
            "exchange_even_preserved": True,
            "exchange_odd_flips": True,
            "odd_squared_preserved": True,
        },
    }


def extract_branches(
    result: Mapping[str, Any],
) -> dict[str, Any]:
    branches: dict[str, Any] = {}

    for key in BRANCH_KEYS:
        if key in result:
            branches[key] = deepcopy(
                result[key]
            )

    for container_name in (
        "human_layer",
        "human",
        "mind",
        "cognitive_flow",
        "thought",
    ):
        container = result.get(
            container_name
        )

        if not isinstance(
            container,
            Mapping,
        ):
            continue

        for key in BRANCH_KEYS:
            if (
                key in container
                and key not in branches
            ):
                branches[key] = deepcopy(
                    container[key]
                )

    return branches


def observe_state_orientation(
    cycle_result: Any,
    *,
    boundary: Any = None,
    reference: Any = None,
    history: Any = None,
) -> dict[str, Any]:
    """
    Observe one completed thinking-cycle result.

    No supplied object is mutated.
    """

    if not isinstance(
        cycle_result,
        Mapping,
    ):
        return {
            "schema": SCHEMA,
            "status": "not_observed",
            "reason":
                "cycle_result_is_not_mapping",

            "decision_authority": False,
            "automatic_execution": False,
            "state_write": False,
            "state_commit": False,
        }

    before = stable_json(
        cycle_result
    )

    branches = extract_branches(
        cycle_result
    )

    available = [
        key
        for key in BRANCH_KEYS
        if key in branches
    ]

    pair_names: list[str] = []
    decomposition = None

    if len(available) >= 2:
        pair_names = available[:2]

        decomposition = decompose_pair(
            branches[
                pair_names[0]
            ],
            branches[
                pair_names[1]
            ],
        )

    report = {
        "schema": SCHEMA,
        "status": "observed",

        "input_digest": digest(
            cycle_result
        ),

        "available_branches":
            available,

        "decomposed_pair":
            pair_names,

        "decomposition":
            decomposition,

        "boundary":
            deepcopy(boundary),

        "reference":
            deepcopy(reference),

        "history":
            deepcopy(history),

        "principles": {
            "full_state_precedes_projection":
                True,

            "even_content_is_exchange_invariant":
                True,

            "odd_content_changes_sign_under_exchange":
                True,

            "odd_magnitude_does_not_select_orientation":
                True,

            "orientation_requires_explicit_basis":
                True,

            "history_belongs_to_reader_orientation":
                True,

            "mirror_is_not_time_reversal":
                True,
        },

        "decision_authority": False,
        "automatic_execution": False,
        "main_answer_write": False,
        "possible_branch_write": False,
        "winner_selection": False,
        "state_write": False,
        "state_commit": False,
        "replace_existing_logic": False,
    }

    after = stable_json(
        cycle_result
    )

    if after != before:
        raise RuntimeError(
            "state orientation observer mutated input"
        )

    return report
