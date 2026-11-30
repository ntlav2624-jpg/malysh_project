#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from malysh_system.thinking_cycle import (
    run_thinking_cycle,
)


def run_cycle():
    return run_thinking_cycle(
        data=[
            1,
            2,
            3,
            4,
            5,
        ],

        old_result={},

        observer_field_enabled=True,

        observer_field_count=64,

        observer_field_external_salience=[
            0.0,
            1.0,
            0.0,
            0.0,
            0.0,
        ],
    )


def test_reobservation_runs_after_joint_choice():
    result = run_cycle()

    reobservation = result[
        "observer_field_reobservation"
    ]

    assert reobservation["status"] == "completed"

    assert reobservation["passes_used"] == 1

    assert (
        reobservation["max_additional_passes"]
        == 1
    )

    assert reobservation["second"]["status"] == "ok"

    assert (
        reobservation["comparison"][
            "field_changed"
        ]
        is True
    )


def test_reobservation_is_published_and_remembered():
    result = run_cycle()

    mind = result["mind"]

    assert (
        "ObserverFieldReobservation"
        in mind["observations"]
    )

    assert (
        "OBSERVER_FIELD_REOBSERVATION"
        in mind["reflections"]
    )

    assert (
        "ObserverFieldReobservation"
        in mind["experience"]
    )

    experience = mind["experience"][
        "ObserverFieldReobservation"
    ]

    assert experience["revisable"] is True
    assert experience["canonical_claim"] is False


def test_reobservation_preserves_protected_state():
    result = run_cycle()

    invariants = result["invariants"]

    assert (
        invariants[
            "observer_field_reobservation_"
            "canonical_preserved"
        ]
        is True
    )

    assert (
        invariants[
            "observer_field_reobservation_"
            "human_preserved"
        ]
        is True
    )

    assert (
        invariants[
            "observer_field_reobservation_"
            "no_authority"
        ]
        is True
    )

    assert (
        invariants[
            "observer_field_reobservation_"
            "no_winner"
        ]
        is True
    )


def test_reobservation_is_bounded():
    result = run_cycle()

    reobservation = result[
        "observer_field_reobservation"
    ]

    assert reobservation["passes_used"] <= 1

    assert (
        result["invariants"][
            "observer_field_reobservation_bounded"
        ]
        is True
    )

    assert reobservation["automatic_execution"] is False
    assert reobservation["external_action"] is False
    assert reobservation["canonical_write"] is False
    assert reobservation["branch_replacement"] is False
