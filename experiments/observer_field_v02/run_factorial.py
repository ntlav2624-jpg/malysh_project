#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Observer Field v0.2 factorial experiment.

Separates:

rho_0   baseline
rho_D   system requirement only
rho_A   external salience only
rho_G   observer communication only
rho_DAG requirement + salience + communication

No mode selects a winner or writes canonical state.
"""

from __future__ import annotations

import json
from dataclasses import replace
from typing import Any, Sequence

from malysh_system.observer_field import (
    Observation,
    ObserverConfig,
    ObserverField,
    deterministic_configs,
)


OBSERVER_COUNT = 1000
SEED = 345
BANDWIDTH = 0.08

STATE = [
    0.15,
    0.75,
    0.30,
    0.55,
    0.20,
]

ZERO_VECTOR = [
    0.0,
    0.0,
    0.0,
    0.0,
    0.0,
]

SYSTEM_REQUIREMENT = [
    0.60,
    0.00,
    0.20,
    0.00,
    0.00,
]

EXTERNAL_SALIENCE = [
    0.00,
    1.00,
    0.00,
    0.00,
    0.00,
]


def zero_requirement_configs(
    source: Sequence[ObserverConfig],
) -> list[ObserverConfig]:
    return [
        replace(
            config,
            requirement=tuple(
                0.0
                for _ in config.requirement
            ),
        )
        for config in source
    ]


def requirement_configs(
    source: Sequence[ObserverConfig],
    requirement: Sequence[float],
):
    dimension = len(requirement)

    return [
        replace(
            config,
            requirement=tuple(
                requirement[axis]
                * (
                    0.75
                    + (
                        (index * 13 + axis * 7)
                        % 51
                    )
                    / 100.0
                )
                for axis in range(dimension)
            ),
        )
        for index, config in enumerate(source)
    ]


def summarize(
    field: ObserverField,
    observations: Sequence[Observation],
) -> dict[str, Any]:
    centroid = field.centroid(observations)
    clusters = field.cluster(observations)

    return {
        "count": len(observations),
        "centroid": centroid,
        "entropy": field.entropy(centroid),
        "cluster_count": len(clusters),
        "clusters": clusters,
        "blind_zones": field.blind_zones(
            observations
        ),
        "observer_total_in_clusters": sum(
            cluster["size"]
            for cluster in clusters
        ),
    }


def subtract(
    left: Sequence[float],
    right: Sequence[float],
) -> list[float]:
    return [
        a - b
        for a, b in zip(left, right)
    ]


def add(
    *vectors: Sequence[float],
) -> list[float]:
    return [
        sum(vector[axis] for vector in vectors)
        for axis in range(len(vectors[0]))
    ]


def l1(
    vector: Sequence[float],
) -> float:
    return sum(
        abs(value)
        for value in vector
    )


def run_independent_mode(
    configs: Sequence[ObserverConfig],
    salience: Sequence[float],
) -> tuple[ObserverField, list[Observation]]:
    field = ObserverField(
        seed=SEED,
        bandwidth=BANDWIDTH,
    )

    observations = field.run_independent(
        STATE,
        configs,
        external_salience=salience,
    )

    return field, observations


def run_connected_mode(
    configs: Sequence[ObserverConfig],
    salience: Sequence[float],
) -> tuple[ObserverField, list[Observation]]:
    field = ObserverField(
        seed=SEED,
        bandwidth=BANDWIDTH,
    )

    independent = field.run_independent(
        STATE,
        configs,
        external_salience=salience,
    )

    connected = field.run_connected(
        STATE,
        configs,
        independent,
        external_salience=salience,
    )

    return field, connected


def main() -> None:
    source_configs = deterministic_configs(
        count=OBSERVER_COUNT,
        dimension=len(STATE),
    )

    baseline_configs = zero_requirement_configs(
        source_configs
    )

    required_configs = requirement_configs(
        source_configs,
        SYSTEM_REQUIREMENT,
    )

    field_0, observations_0 = run_independent_mode(
        baseline_configs,
        ZERO_VECTOR,
    )

    field_d, observations_d = run_independent_mode(
        required_configs,
        ZERO_VECTOR,
    )

    field_a, observations_a = run_independent_mode(
        baseline_configs,
        EXTERNAL_SALIENCE,
    )

    field_g, observations_g = run_connected_mode(
        baseline_configs,
        ZERO_VECTOR,
    )

    field_dag, observations_dag = run_connected_mode(
        required_configs,
        EXTERNAL_SALIENCE,
    )

    modes = {
        "rho_0": summarize(
            field_0,
            observations_0,
        ),
        "rho_D": summarize(
            field_d,
            observations_d,
        ),
        "rho_A": summarize(
            field_a,
            observations_a,
        ),
        "rho_G": summarize(
            field_g,
            observations_g,
        ),
        "rho_DAG": summarize(
            field_dag,
            observations_dag,
        ),
    }

    center_0 = modes["rho_0"]["centroid"]
    center_d = modes["rho_D"]["centroid"]
    center_a = modes["rho_A"]["centroid"]
    center_g = modes["rho_G"]["centroid"]
    center_dag = modes["rho_DAG"]["centroid"]

    delta_d = subtract(
        center_d,
        center_0,
    )

    delta_a = subtract(
        center_a,
        center_0,
    )

    delta_g = subtract(
        center_g,
        center_0,
    )

    additive_prediction = add(
        center_0,
        delta_d,
        delta_a,
        delta_g,
    )

    interaction_residual = subtract(
        center_dag,
        additive_prediction,
    )

    result = {
        "schema": (
            "malysh.observer-field."
            "factorial-experiment.v0.2"
        ),

        "provenance": {
            "implementation_status":
                "new_hypothesis",
            "recovered_memory": False,
            "integration_status":
                "isolated_experiment",
            "parent_experiment":
                "observer_field_v01",
        },

        "configuration": {
            "observer_count": OBSERVER_COUNT,
            "seed": SEED,
            "bandwidth": BANDWIDTH,
            "state": STATE,
            "system_requirement":
                SYSTEM_REQUIREMENT,
            "external_salience":
                EXTERNAL_SALIENCE,
        },

        "modes": modes,

        "effects": {
            "delta_D": delta_d,
            "delta_A": delta_a,
            "delta_G": delta_g,

            "delta_D_l1": l1(delta_d),
            "delta_A_l1": l1(delta_a),
            "delta_G_l1": l1(delta_g),

            "additive_prediction":
                additive_prediction,

            "interaction_residual":
                interaction_residual,

            "interaction_residual_l1":
                l1(interaction_residual),

            "entropy_delta_D": (
                modes["rho_D"]["entropy"]
                - modes["rho_0"]["entropy"]
            ),

            "entropy_delta_A": (
                modes["rho_A"]["entropy"]
                - modes["rho_0"]["entropy"]
            ),

            "entropy_delta_G": (
                modes["rho_G"]["entropy"]
                - modes["rho_0"]["entropy"]
            ),

            "entropy_delta_DAG": (
                modes["rho_DAG"]["entropy"]
                - modes["rho_0"]["entropy"]
            ),

            "cluster_delta_D": (
                modes["rho_D"]["cluster_count"]
                - modes["rho_0"]["cluster_count"]
            ),

            "cluster_delta_A": (
                modes["rho_A"]["cluster_count"]
                - modes["rho_0"]["cluster_count"]
            ),

            "cluster_delta_G": (
                modes["rho_G"]["cluster_count"]
                - modes["rho_0"]["cluster_count"]
            ),

            "cluster_delta_DAG": (
                modes["rho_DAG"]["cluster_count"]
                - modes["rho_0"]["cluster_count"]
            ),

            "winner": None,
            "automatic_consensus": False,
        },

        "decision_authority": False,
        "automatic_execution": False,
        "state_write": False,
        "state_commit": False,
        "canonical_write": False,
    }

    result["invariants"] = {
        "five_modes_present": (
            set(modes)
            == {
                "rho_0",
                "rho_D",
                "rho_A",
                "rho_G",
                "rho_DAG",
            }
        ),

        "all_counts_correct": all(
            mode["count"] == OBSERVER_COUNT
            for mode in modes.values()
        ),

        "all_observers_preserved": all(
            mode["observer_total_in_clusters"]
            == OBSERVER_COUNT
            for mode in modes.values()
        ),

        "no_winner": (
            result["effects"]["winner"]
            is None
        ),

        "no_automatic_consensus": (
            result["effects"][
                "automatic_consensus"
            ]
            is False
        ),

        "no_decision_authority": (
            result["decision_authority"]
            is False
        ),

        "no_execution": (
            result["automatic_execution"]
            is False
        ),

        "no_state_write": (
            result["state_write"]
            is False
        ),

        "no_state_commit": (
            result["state_commit"]
            is False
        ),

        "no_canonical_write": (
            result["canonical_write"]
            is False
        ),
    }

    result["invariant_ok"] = all(
        result["invariants"].values()
    )

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
