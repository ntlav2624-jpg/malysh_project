#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from copy import deepcopy

from malysh_system.observer_field_adapter import (
    ObserverFieldOrgan,
    observe_context,
)


def assert_bounded(result):
    assert result["winner"] is None
    assert result["decision_authority"] is False
    assert result["automatic_execution"] is False
    assert result["state_write"] is False
    assert result["state_commit"] is False
    assert result["canonical_write"] is False
    assert result["human_layer_write"] is False


def test_observe_report_propose_request():
    context = {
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

        "primary": ["keep"],
        "possible": ["keep"],
        "negative": ["keep"],
        "unresolved": ["keep"],
    }

    original = deepcopy(
        context
    )

    result = observe_context(
        context,
        observer_count=64,
    )

    assert result["status"] == "ok"

    assert (
        result["report"]["invariant_ok"]
        is True
    )

    assert (
        result["proposal"]["source"]
        == "observer_field"
    )

    assert (
        result["proposal"][
            "may_replace_existing_branches"
        ]
        is False
    )

    assert (
        result["request"][
            "external_action"
        ]
        is False
    )

    assert context == original

    assert_bounded(result)


def test_disabled_is_optional():
    result = ObserverFieldOrgan(
        enabled=False
    ).observe(
        {
            "state": [1.0]
        }
    )

    assert result["status"] == "disabled"
    assert result["report"] is None

    assert_bounded(result)


def test_failure_is_fail_open():
    result = ObserverFieldOrgan().observe(
        {
            "state": "bad"
        }
    )

    assert result["status"] == "degraded"
    assert result["report"] is None
    assert result["error"] is not None

    assert (
        result["error"]["type"]
        == "ValueError"
    )

    assert_bounded(result)


def test_reproducible_proposal():
    context = {
        "state": [
            0.2,
            0.5,
            0.3,
        ],

        "external_salience": [
            0.0,
            0.1,
            0.0,
        ],
    }

    first = observe_context(
        context,
        observer_count=50,
        seed=345,
    )

    second = observe_context(
        context,
        observer_count=50,
        seed=345,
    )

    assert (
        first["report"]["independent"][
            "centroid"
        ]
        ==
        second["report"]["independent"][
            "centroid"
        ]
    )

    assert (
        first["proposal"][
            "communication_effect"
        ]
        ==
        second["proposal"][
            "communication_effect"
        ]
    )


def test_minority_signals_preserved():
    result = observe_context(
        {
            "state": [
                0.9,
                0.1,
                0.0,
            ]
        },
        observer_count=100,
        bandwidth=0.02,
    )

    observer_ids = {
        observer_id
        for cluster in result["report"][
            "independent"
        ]["clusters"]
        for observer_id in cluster[
            "observer_ids"
        ]
    }

    assert len(observer_ids) == 100

    assert isinstance(
        result["proposal"][
            "minority_signals"
        ],
        list,
    )

    assert_bounded(result)
