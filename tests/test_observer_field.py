#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from copy import deepcopy

from malysh_system.observer_field import (
    Observation,
    ObserverField,
    deterministic_configs,
)


def test_observer_field_is_observational_only():
    state = [
        0.2,
        0.4,
        0.1,
        0.3,
    ]

    original_state = deepcopy(state)

    configs = deterministic_configs(
        count=64,
        dimension=len(state),
    )

    field = ObserverField(
        seed=7,
        bandwidth=0.15,
    )

    independent = field.run_independent(
        state,
        configs,
        external_salience=[
            0.0,
            1.0,
            0.0,
            0.0,
        ],
    )

    connected = field.run_connected(
        state,
        configs,
        independent,
        external_salience=[
            0.0,
            1.0,
            0.0,
            0.0,
        ],
    )

    result = field.analyse(
        independent,
        connected,
    )

    assert state == original_state
    assert result["invariant_ok"] is True
    assert result["effects"]["winner"] is None
    assert result["decision_authority"] is False
    assert result["automatic_execution"] is False
    assert result["state_write"] is False
    assert result["state_commit"] is False
    assert result["canonical_write"] is False


def test_all_observers_are_preserved():
    state = [
        0.9,
        0.1,
        0.0,
    ]

    configs = deterministic_configs(
        count=100,
        dimension=len(state),
    )

    field = ObserverField(
        seed=11,
        bandwidth=0.02,
    )

    observations = field.run_independent(
        state,
        configs,
    )

    clusters = field.cluster(
        observations
    )

    assert len(observations) == 100

    assert sum(
        cluster["size"]
        for cluster in clusters
    ) == 100

    preserved_ids = {
        observer_id
        for cluster in clusters
        for observer_id in cluster["observer_ids"]
    }

    expected_ids = {
        config.observer_id
        for config in configs
    }

    assert preserved_ids == expected_ids


def test_external_salience_changes_field():
    state = [
        0.2,
        0.2,
        0.2,
    ]

    configs = deterministic_configs(
        count=50,
        dimension=len(state),
    )

    baseline_field = ObserverField(
        seed=13
    )

    salient_field = ObserverField(
        seed=13
    )

    baseline = baseline_field.run_independent(
        state,
        configs,
        external_salience=[
            0.0,
            0.0,
            0.0,
        ],
    )

    salient = salient_field.run_independent(
        state,
        configs,
        external_salience=[
            0.0,
            2.0,
            0.0,
        ],
    )

    assert (
        baseline_field.centroid(baseline)
        != salient_field.centroid(salient)
    )


def test_communication_is_measured_not_truth():
    state = [
        0.1,
        0.4,
        0.2,
        0.8,
        0.3,
    ]

    configs = deterministic_configs(
        count=100,
        dimension=len(state),
    )

    field = ObserverField(
        seed=17
    )

    independent = field.run_independent(
        state,
        configs,
    )

    connected = field.run_connected(
        state,
        configs,
        independent,
    )

    result = field.analyse(
        independent,
        connected,
    )

    assert (
        result["effects"]["social_l1_drift"]
        >= 0.0
    )

    assert (
        result["effects"]["automatic_consensus"]
        is False
    )

    assert (
        result["effects"]["minority_clusters_preserved"]
        is True
    )

    assert result["effects"]["winner"] is None


def test_reproducibility_without_noise():
    state = [
        0.3,
        0.7,
        0.5,
    ]

    configs = deterministic_configs(
        count=100,
        dimension=len(state),
    )

    first_field = ObserverField(
        seed=345
    )

    second_field = ObserverField(
        seed=345
    )

    first = first_field.run_independent(
        state,
        configs,
    )

    second = second_field.run_independent(
        state,
        configs,
    )

    assert all(
        isinstance(item, Observation)
        for item in first
    )

    assert [
        item.focus
        for item in first
    ] == [
        item.focus
        for item in second
    ]
