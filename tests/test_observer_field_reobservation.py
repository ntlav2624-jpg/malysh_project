#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from copy import deepcopy

from malysh_system.observer_field_adapter import (
    observe_context,
)

from malysh_system.observer_field_reobservation import (
    run_bounded_reobservation,
)


def make_context():
    return {
        "state": [
            0.15,
            0.75,
            0.30,
            0.55,
            0.20,
        ],

        "external_salience": [
            0.0,
            1.0,
            0.0,
            0.0,
            0.0,
        ],

        "primary": ["preserve"],
        "possible": ["preserve"],
        "negative": ["preserve"],
        "unresolved": ["preserve"],
    }


def make_joint_request():
    return {
        "unresolved": [
            {
                "type":
                    "observer_field_reobservation",

                "reason":
                    "preserve_and_recheck_"
                    "minority_signals",
            },

            {
                "type":
                    "observer_field_reobservation",

                "reason":
                    "compare_independent_and_"
                    "connected_fields",
            },
        ]
    }


def assert_bounded(result):
    assert result["winner"] is None
    assert result["passes_used"] <= 1

    assert (
        result["max_additional_passes"]
        == 1
    )

    assert result["decision_authority"] is False
    assert result["automatic_execution"] is False
    assert result["external_action"] is False
    assert result["state_write"] is False
    assert result["state_commit"] is False
    assert result["canonical_write"] is False
    assert result["human_layer_write"] is False
    assert result["branch_replacement"] is False


def test_requested_second_pass_completes():
    context = make_context()
    original = deepcopy(context)

    first = observe_context(
        context,
        observer_count=64,
        seed=345,
    )

    result = run_bounded_reobservation(
        context,
        first,
        make_joint_request(),
        observer_count=64,
    )

    assert result["status"] == "completed"
    assert result["passes_used"] == 1
    assert result["second"]["status"] == "ok"

    assert (
        result["comparison"][
            "field_changed"
        ]
        is True
    )

    assert (
        result["comparison"][
            "independent_centroid_l1"
        ]
        > 0.0
    )

    assert context == original

    assert_bounded(result)


def test_no_request_means_no_second_pass():
    context = make_context()

    first = observe_context(
        context,
        observer_count=32,
    )

    result = run_bounded_reobservation(
        context,
        first,
        {
            "unresolved": []
        },
        observer_count=32,
    )

    assert result["status"] == "not_requested"
    assert result["passes_used"] == 0
    assert result["second"] is None

    assert_bounded(result)


def test_bad_first_result_is_not_executed():
    result = run_bounded_reobservation(
        make_context(),
        {
            "status": "degraded"
        },
        make_joint_request(),
    )

    assert result["status"] == "not_available"
    assert result["passes_used"] == 0

    assert_bounded(result)


def test_maximum_one_additional_pass():
    context = make_context()

    first = observe_context(
        context,
        observer_count=32,
    )

    result = run_bounded_reobservation(
        context,
        first,
        make_joint_request(),
        observer_count=32,
    )

    assert result["passes_used"] == 1
    assert result["max_additional_passes"] == 1

    assert_bounded(result)


def test_failure_degrades_without_throwing():
    context = make_context()

    first = observe_context(
        context,
        observer_count=32,
    )

    result = run_bounded_reobservation(
        {
            "state": [1.0, 2.0],
            "external_salience": [1.0],
        },
        first,
        make_joint_request(),
    )

    assert result["status"] == "degraded"
    assert result["error"] is not None

    assert_bounded(result)
