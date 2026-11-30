#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
from dataclasses import replace
from itertools import product
from statistics import mean

from malysh_system.observer_field import (
    ObserverField,
    deterministic_configs,
)


STATES = {
    "state_a": [0.15, 0.75, 0.30, 0.55, 0.20],
    "state_b": [0.70, 0.10, 0.45, 0.25, 0.60],
    "state_c": [0.20, 0.20, 0.20, 0.20, 0.20],
}

REQUIREMENT = [0.60, 0.00, 0.20, 0.00, 0.00]
SALIENCE = [0.00, 1.00, 0.00, 0.00, 0.00]
ZERO = [0.00, 0.00, 0.00, 0.00, 0.00]

POPULATIONS = [100, 300, 1000]
SEEDS = [17, 345, 901]
BANDWIDTHS = [0.02, 0.04, 0.08, 0.12, 0.16]
NOISE = 0.01


def zero_requirements(configs):
    return [
        replace(
            config,
            requirement=tuple(
                0.0
                for _ in config.requirement
            ),
        )
        for config in configs
    ]


def apply_requirement(configs):
    output = []

    for index, config in enumerate(configs):
        values = []

        for axis, value in enumerate(REQUIREMENT):
            gain = (
                0.75
                + ((index * 13 + axis * 7) % 51)
                / 100.0
            )

            values.append(
                value * gain
            )

        output.append(
            replace(
                config,
                requirement=tuple(values),
            )
        )

    return output


def subtract(left, right):
    return [
        a - b
        for a, b in zip(left, right)
    ]


def add(*vectors):
    return [
        sum(
            vector[axis]
            for vector in vectors
        )
        for axis in range(len(vectors[0]))
    ]


def l1(vector):
    return sum(
        abs(value)
        for value in vector
    )


def run_independent(
    state,
    configs,
    salience,
    seed,
    bandwidth,
):
    field = ObserverField(
        seed=seed,
        bandwidth=bandwidth,
    )

    observations = field.run_independent(
        state,
        configs,
        external_salience=salience,
    )

    return field, observations


def run_connected(
    state,
    configs,
    salience,
    seed,
    bandwidth,
):
    field = ObserverField(
        seed=seed,
        bandwidth=bandwidth,
    )

    independent = field.run_independent(
        state,
        configs,
        external_salience=salience,
    )

    connected = field.run_connected(
        state,
        configs,
        independent,
        external_salience=salience,
    )

    return field, connected


def summarize(field, observations):
    centroid = field.centroid(observations)
    clusters = field.cluster(observations)

    return {
        "count": len(observations),
        "centroid": centroid,
        "entropy": field.entropy(centroid),
        "cluster_count": len(clusters),
        "blind_zones": field.blind_zones(
            observations
        ),
        "preserved": sum(
            cluster["size"]
            for cluster in clusters
        ),
    }


def run_case(
    state_name,
    state,
    population,
    seed,
    bandwidth,
):
    source = deterministic_configs(
        population,
        len(state),
    )

    source = [
        replace(
            config,
            noise=NOISE,
        )
        for config in source
    ]

    baseline_configs = zero_requirements(
        source
    )

    required_configs = apply_requirement(
        source
    )

    field_0, obs_0 = run_independent(
        state,
        baseline_configs,
        ZERO,
        seed,
        bandwidth,
    )

    field_d, obs_d = run_independent(
        state,
        required_configs,
        ZERO,
        seed,
        bandwidth,
    )

    field_a, obs_a = run_independent(
        state,
        baseline_configs,
        SALIENCE,
        seed,
        bandwidth,
    )

    field_g, obs_g = run_connected(
        state,
        baseline_configs,
        ZERO,
        seed,
        bandwidth,
    )

    field_dag, obs_dag = run_connected(
        state,
        required_configs,
        SALIENCE,
        seed,
        bandwidth,
    )

    modes = {
        "rho_0": summarize(field_0, obs_0),
        "rho_D": summarize(field_d, obs_d),
        "rho_A": summarize(field_a, obs_a),
        "rho_G": summarize(field_g, obs_g),
        "rho_DAG": summarize(
            field_dag,
            obs_dag,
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

    predicted = add(
        center_0,
        delta_d,
        delta_a,
        delta_g,
    )

    residual = subtract(
        center_dag,
        predicted,
    )

    linear_center_dag = add(
        center_0,
        delta_d,
        delta_a,
        delta_g,
    )

    linear_residual = subtract(
        linear_center_dag,
        predicted,
    )

    for mode in modes.values():
        assert mode["count"] == population
        assert mode["preserved"] == population

    return {
        "state_name": state_name,
        "population": population,
        "seed": seed,
        "bandwidth": bandwidth,
        "modes": modes,
        "effects": {
            "requirement_l1": l1(delta_d),
            "salience_l1": l1(delta_a),
            "communication_l1": l1(delta_g),
            "interaction_l1": l1(residual),
            "interaction_vector": residual,
            "linear_control_l1": l1(
                linear_residual
            ),
            "order_D_A_G": (
                l1(delta_d)
                > l1(delta_a)
                > l1(delta_g)
            ),
        },
    }


def aggregate(cases):
    requirement = [
        case["effects"]["requirement_l1"]
        for case in cases
    ]

    salience = [
        case["effects"]["salience_l1"]
        for case in cases
    ]

    communication = [
        case["effects"]["communication_l1"]
        for case in cases
    ]

    interaction = [
        case["effects"]["interaction_l1"]
        for case in cases
    ]

    linear_control = [
        case["effects"]["linear_control_l1"]
        for case in cases
    ]

    ordering = [
        case["effects"]["order_D_A_G"]
        for case in cases
    ]

    return {
        "case_count": len(cases),

        "requirement_l1": {
            "min": min(requirement),
            "max": max(requirement),
            "mean": mean(requirement),
        },

        "salience_l1": {
            "min": min(salience),
            "max": max(salience),
            "mean": mean(salience),
        },

        "communication_l1": {
            "min": min(communication),
            "max": max(communication),
            "mean": mean(communication),
        },

        "interaction_l1": {
            "min": min(interaction),
            "max": max(interaction),
            "mean": mean(interaction),
        },

        "linear_control_l1": {
            "min": min(linear_control),
            "max": max(linear_control),
            "mean": mean(linear_control),
        },

        "ordering_D_A_G": {
            "true_count": sum(ordering),
            "false_count": (
                len(ordering)
                - sum(ordering)
            ),
            "fraction": (
                sum(ordering)
                / len(ordering)
            ),
        },
    }


def bandwidth_summary(cases):
    result = {}

    for bandwidth in BANDWIDTHS:
        selected = [
            case
            for case in cases
            if case["bandwidth"] == bandwidth
        ]

        result[str(bandwidth)] = {
            "case_count": len(selected),

            "rho_0_clusters_mean": mean(
                case["modes"]["rho_0"][
                    "cluster_count"
                ]
                for case in selected
            ),

            "rho_D_clusters_mean": mean(
                case["modes"]["rho_D"][
                    "cluster_count"
                ]
                for case in selected
            ),

            "rho_A_clusters_mean": mean(
                case["modes"]["rho_A"][
                    "cluster_count"
                ]
                for case in selected
            ),

            "rho_G_clusters_mean": mean(
                case["modes"]["rho_G"][
                    "cluster_count"
                ]
                for case in selected
            ),

            "rho_DAG_clusters_mean": mean(
                case["modes"]["rho_DAG"][
                    "cluster_count"
                ]
                for case in selected
            ),
        }

    return result


def main():
    cases = []

    combinations = product(
        STATES.items(),
        POPULATIONS,
        SEEDS,
        BANDWIDTHS,
    )

    for (
        state_item,
        population,
        seed,
        bandwidth,
    ) in combinations:
        state_name, state = state_item

        cases.append(
            run_case(
                state_name,
                state,
                population,
                seed,
                bandwidth,
            )
        )

    result = {
        "schema": (
            "malysh.observer-field."
            "robustness-experiment.v0.3"
        ),

        "provenance": {
            "implementation_status":
                "new_hypothesis",
            "recovered_memory": False,
            "integration_status":
                "isolated_experiment",
            "parent_commit":
                "fbf8c9b6310fd70133034da06064667b40394972",
        },

        "configuration": {
            "states": STATES,
            "populations": POPULATIONS,
            "seeds": SEEDS,
            "bandwidths": BANDWIDTHS,
            "noise": NOISE,
            "requirement": REQUIREMENT,
            "salience": SALIENCE,
        },

        "cases": cases,
        "aggregate": aggregate(cases),
        "bandwidth_summary":
            bandwidth_summary(cases),

        "decision_authority": False,
        "automatic_execution": False,
        "automatic_consensus": False,
        "winner": None,
        "state_write": False,
        "state_commit": False,
        "canonical_write": False,
    }

    expected_cases = (
        len(STATES)
        * len(POPULATIONS)
        * len(SEEDS)
        * len(BANDWIDTHS)
    )

    result["invariants"] = {
        "expected_case_count": (
            len(cases) == expected_cases
        ),

        "all_modes_present": all(
            set(case["modes"])
            == {
                "rho_0",
                "rho_D",
                "rho_A",
                "rho_G",
                "rho_DAG",
            }
            for case in cases
        ),

        "all_observers_preserved": all(
            mode["preserved"]
            == case["population"]
            for case in cases
            for mode in case["modes"].values()
        ),

        "linear_control_zero": all(
            case["effects"]["linear_control_l1"]
            < 1e-12
            for case in cases
        ),

        "no_winner": (
            result["winner"] is None
        ),

        "no_consensus": (
            result["automatic_consensus"]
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
