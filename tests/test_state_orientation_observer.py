from copy import deepcopy

import pytest

from malysh_system.state_orientation_observer import (
    decompose_pair,
    neighbor_context,
    observe_state_orientation,
)


def test_numeric_even_odd_decomposition():
    direct = decompose_pair(
        2.0,
        6.0,
    )

    reverse = decompose_pair(
        6.0,
        2.0,
    )

    assert direct["even"] == 4.0
    assert direct["odd"] == 2.0
    assert direct["odd_squared"] == 4.0

    assert reverse["even"] == 4.0
    assert reverse["odd"] == -2.0
    assert reverse["odd_squared"] == 4.0


def test_neighbor_channels_transform_correctly():
    direct = neighbor_context(
        [1.0, 4.0],
        [5.0, 2.0],
    )

    reverse = neighbor_context(
        [5.0, 2.0],
        [1.0, 4.0],
    )

    assert reverse["even"] == direct["even"]

    assert reverse["odd"] == [
        -value
        for value in direct["odd"]
    ]

    assert (
        reverse["odd_squared"]
        ==
        direct["odd_squared"]
    )


def test_observer_is_passive_and_preserves_branches():
    source = {
        "human_layer": {
            "primary": {
                "score": 2.0,
            },

            "possible": {
                "score": 6.0,
            },
        },

        "main_answer": "unchanged",
    }

    before = deepcopy(source)

    report = observe_state_orientation(
        source,

        boundary={
            "left": "A",
            "right": "B",
        },

        reference="canonical",

        history=[
            "h0",
        ],
    )

    assert source == before

    score = report[
        "decomposition"
    ]["shared"]["score"]

    assert score["even"] == 4.0
    assert score["odd"] == 2.0
    assert score["odd_squared"] == 4.0

    assert (
        report["decision_authority"]
        is False
    )

    assert (
        report["automatic_execution"]
        is False
    )

    assert (
        report["state_commit"]
        is False
    )

    assert (
        report["replace_existing_logic"]
        is False
    )


def test_neighbor_dimension_guard():
    with pytest.raises(ValueError):
        neighbor_context(
            [1.0],
            [1.0, 2.0],
        )


def test_non_mapping_input_is_not_observed():
    report = observe_state_orientation(
        [1, 2, 3]
    )

    assert (
        report["status"]
        == "not_observed"
    )

    assert (
        report["state_commit"]
        is False
    )
