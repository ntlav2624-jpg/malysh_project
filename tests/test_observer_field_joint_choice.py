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


def test_joint_choice_reads_observer_field_proposal():
    result = run_cycle()

    joint = result["joint_choice"]["data"]

    material = joint["observer_field"]

    assert material["available"] is True

    assert material["status"] == "ok"

    assert len(
        material["possible_candidates"]
    ) >= 1

    assert len(
        material["minority_signals"]
    ) >= 1

    assert material["vote_weight"] is None
    assert material["winner"] is None

    assert (
        material["decision_authority"]
        is False
    )

    assert (
        material["automatic_execution"]
        is False
    )

    assert (
        material[
            "may_replace_existing_branches"
        ]
        is False
    )


def test_observer_field_minorities_enter_support():
    result = run_cycle()

    support = result[
        "joint_choice"
    ]["data"]["support"]

    minority = [
        item
        for item in support
        if (
            item["source"]
            ==
            "ObserverField:minority"
        )
    ]

    assert minority

    assert all(
        item["vote_weight"] is None
        for item in minority
    )

    assert all(
        item["winner"] is None
        for item in minority
    )


def test_reobservation_enters_unresolved():
    result = run_cycle()

    unresolved = result[
        "joint_choice"
    ]["data"]["unresolved"]

    requests = [
        item
        for item in unresolved
        if (
            item.get("type")
            ==
            "observer_field_reobservation"
        )
    ]

    assert requests

    assert all(
        item["safe_internal_request"]
        is True
        for item in requests
    )

    assert all(
        item["external_action"]
        is False
        for item in requests
    )

    assert all(
        item["canonical_write"]
        is False
        for item in requests
    )


def test_observer_material_does_not_select_winner():
    result = run_cycle()

    joint = result["joint_choice"]["data"]
    deliberation = joint["deliberation"]

    assert deliberation["winner"] is None

    assert (
        deliberation[
            "majority_vote_used"
        ]
        is False
    )

    assert (
        deliberation[
            "vote_count_used"
        ]
        is False
    )

    assert (
        deliberation[
            "execution_authorized"
        ]
        is False
    )

    assert joint["invariant_ok"] is True
