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

REQUIREMENT_DIRECTION = [
    0.60,
    0.00,
    0.20,
    0.00,
    0.00,
]

SALIENCE_DIRECTION = [
    0.00,
    1.00,
    0.00,
    0.00,
    0.00,
]

POPULATIONS = [100, 300, 1000]
SEEDS = [17, 345, 901]
BUDGETS = [0.05, 0.10, 0.20]
NOISE = 0.01
BANDWIDTH = 0.08


def normalize_l1(vector, budget):
    magnitude = sum(
        abs(value)
        for value in vector
    )

    if magnitude == 0.0:
        raise ValueError(
            "cannot normalize zero vector"
        )

    return [
        budget * value / magnitude
        for value in vector
    ]


def zero_configs(configs):
    output = []

    for config in configs:
        output.append(
            replace(
                config,
                requirement=tuple(
                    0.0
                    for _ in config.requirement
                ),
                salience_gain=1.0,
                communication_gain=1.0,
                noise=NOISE,
            )
        )

    return output


def requirement_configs(configs, vector):
    output = []

    for config in configs:
        output.append(
            replace(
                config,
                requirement=tuple(vector),
                salience_gain=1.0,
                communication_gain=1.0,
                noise=NOISE,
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


def centroid(field, observations):
    return field.centroid(observations)


def observe_direct(
    state,
    configs,
    seed,
    requirement_vector,
    salience_vector,
    communication_vector,
):
    field = ObserverField(
        seed=seed,
        bandwidth=BANDWIDTH,
    )

    configured = requirement_configs(
        configs,
        requirement_vector,
    )

    observations = []

    for config in configured:
        observations.append(
            field.observe(
                state,
                config,
                external_salience=salience_vector,
                communicated_focus=communication_vector,
            )
        )

    return field, observations


def summarize(field, observations):
    center = field.centroid(observations)
    clusters = field.cluster(observations)

    return {
        "count": len(observations),
        "centroid": center,
        "entropy": field.entropy(center),
        "cluster_count": len(clusters),
        "preserved": sum(
            cluster["size"]
            for cluster in clusters
        ),
        "blind_zones": field.blind_zones(
            observations
        ),
    }


def run_case(
    state_name,
    state,
    population,
    seed,
    budget,
):
    dimension = len(state)

    source = deterministic_configs(
        population,
        dimension,
    )

    source = zero_configs(source)

    zero = [
        0.0
        for _ in range(dimension)
    ]

    requirement = normalize_l1(
        REQUIREMENT_DIRECTION,
        budget,
    )

    salience = normalize_l1(
        SALIENCE_DIRECTION,
        budget,
    )

    baseline_field = ObserverField(
        seed=seed,
        bandwidth=BANDWIDTH,
    )

    baseline = baseline_field.run_independent(
        state,
        source,
        external_salience=zero,
    )

    baseline_center = baseline_field.centroid(
        baseline
    )

    communication = normalize_l1(
        baseline_center,
        budget,
    )

    field_d, observations_d = observe_direct(
        state,
        source,
        seed,
        requirement,
        zero,
        zero,
    )

    field_a, observations_a = observe_direct(
        state,
        source,
        seed,
        zero,
        salience,
        zero,
    )

    field_g, observations_g = observe_direct(
        state,
        source,
        seed,
        zero,
        zero,
        communication,
    )

    field_dag, observations_dag = observe_direct(
        state,
        source,
        seed,
        requirement,
        salience,
        communication,
    )

    modes = {
        "rho_0": summarize(
            baseline_field,
            baseline,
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

    interaction = subtract(
        center_dag,
        additive_prediction,
    )

    for mode in modes.values():
        assert mode["count"] == population
        assert mode["preserved"] == population

    return {
        "state_name": state_name,
        "population": population,
        "seed": seed,
        "budget": budget,

        "input_norms": {
            "requirement": l1(requirement),
            "salience": l1(salience),
            "communication": l1(
                communication
            ),
        },

        "input_vectors": {
            "requirement": requirement,
            "salience": salience,
            "communication": communication,
        },

        "modes": modes,

        "effects": {
            "requirement_l1": l1(delta_d),
            "salience_l1": l1(delta_a),
            "communication_l1": l1(delta_g),
            "interaction_l1": l1(interaction),
            "interaction_vector": interaction,

            "largest_effect": max(
                (
                    ("D", l1(delta_d)),
                    ("A", l1(delta_a)),
                    ("G", l1(delta_g)),
                ),
                key=lambda item: item[1],
            )[0],
        },
    }


def aggregate(cases):
    effect_names = [
        "requirement_l1",
        "salience_l1",
        "communication_l1",
        "interaction_l1",
    ]

    summary = {
        "case_count": len(cases),
    }

    for effect_name in effect_names:
        values = [
            case["effects"][effect_name]
            for case in cases
        ]

        summary[effect_name] = {
            "min": min(values),
            "mean": mean(values),
            "max": max(values),
        }

    winners = {
        "D": 0,
        "A": 0,
        "G": 0,
    }

    for case in cases:
        winners[
            case["effects"]["largest_effect"]
        ] += 1

    summary["largest_effect_counts"] = winners

    return summary


def main():
    cases = []

    combinations = product(
        STATES.items(),
        POPULATIONS,
        SEEDS,
        BUDGETS,
    )

    for (
        state_item,
        population,
        seed,
        budget,
    ) in combinations:
        state_name, state = state_item

        cases.append(
            run_case(
                state_name,
                state,
                population,
                seed,
                budget,
            )
        )

    result = {
        "schema": (
            "malysh.observer-field."
            "equal-norm-experiment.v0.4"
        ),

        "provenance": {
            "implementation_status":
                "new_hypothesis",
            "recovered_memory": False,
            "integration_status":
                "isolated_experiment",
            "parent_commit":
                "cc444ed675dd3ba3f8081abb2cc4700f3a8266bf",
        },

        "configuration": {
            "states": STATES,
            "populations": POPULATIONS,
            "seeds": SEEDS,
            "budgets": BUDGETS,
            "noise": NOISE,
            "bandwidth": BANDWIDTH,
        },

        "cases": cases,
        "aggregate": aggregate(cases),

        "winner": None,
        "automatic_consensus": False,
        "decision_authority": False,
        "automatic_execution": False,
        "state_write": False,
        "state_commit": False,
        "canonical_write": False,
    }

    expected_cases = (
        len(STATES)
        * len(POPULATIONS)
        * len(SEEDS)
        * len(BUDGETS)
    )

    result["invariants"] = {
        "expected_case_count": (
            len(cases) == expected_cases
        ),

        "all_input_norms_equal": all(
            abs(
                case["input_norms"]["requirement"]
                - case["budget"]
            ) < 1e-12
            and abs(
                case["input_norms"]["salience"]
                - case["budget"]
            ) < 1e-12
            and abs(
                case["input_norms"]["communication"]
                - case["budget"]
            ) < 1e-12
            for case in cases
        ),

        "all_observers_preserved": all(
            mode["preserved"]
            == case["population"]
            for case in cases
            for mode in case["modes"].values()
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
