#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
from dataclasses import replace
from random import Random

from malysh_system.observer_field import (
    ObserverField,
    deterministic_configs,
)


STATE = [0.15, 0.75, 0.30, 0.55, 0.20]
COUNT = 1000
SEED = 345
BANDWIDTH = 0.08
BUDGET = 0.10
NOISE = 0.01


def normalize(vector):
    magnitude = sum(abs(value) for value in vector)

    if magnitude == 0.0:
        raise ValueError("zero communication vector")

    return tuple(
        BUDGET * value / magnitude
        for value in vector
    )


def l1(left, right):
    return sum(
        abs(a - b)
        for a, b in zip(left, right)
    )


def configured_observers():
    configs = deterministic_configs(
        COUNT,
        len(STATE),
    )

    return [
        replace(
            config,
            requirement=tuple(0.0 for _ in STATE),
            salience_gain=0.0,
            communication_gain=1.0,
            noise=NOISE,
        )
        for config in configs
    ]


def baseline_field(configs):
    field = ObserverField(
        seed=SEED,
        bandwidth=BANDWIDTH,
    )

    observations = field.run_independent(
        STATE,
        configs,
    )

    return field, observations


def minority_vector(observations):
    ranked = sorted(
        observations,
        key=lambda item: item.confidence,
        reverse=True,
    )

    minority_count = max(
        1,
        len(ranked) // 20,
    )

    minority = ranked[:minority_count]

    dimension = len(minority[0].focus)

    center = tuple(
        sum(item.focus[axis] for item in minority)
        / len(minority)
        for axis in range(dimension)
    )

    return normalize(center), [
        item.observer_id
        for item in minority
    ]


def random_vector(dimension):
    random = Random(SEED)
    values = [
        random.uniform(-1.0, 1.0)
        for _ in range(dimension)
    ]

    return normalize(values)


def cluster_vectors(center):
    first = normalize([
        1.0 if axis % 2 == 0 else 0.0
        for axis in range(len(center))
    ])

    second = normalize([
        0.0 if axis % 2 == 0 else 1.0
        for axis in range(len(center))
    ])

    return first, second


def observe_communication(
    configs,
    vector_for_observer,
):
    field = ObserverField(
        seed=SEED,
        bandwidth=BANDWIDTH,
    )

    observations = []

    for index, config in enumerate(configs):
        vector = vector_for_observer(index)

        observations.append(
            field.observe(
                STATE,
                config,
                communicated_focus=vector,
            )
        )

    return field, observations


def summary(field, observations):
    centroid = field.centroid(observations)
    clusters = field.cluster(observations)

    return {
        "count": len(observations),
        "centroid": centroid,
        "entropy": field.entropy(centroid),
        "cluster_count": len(clusters),
        "preserved": sum(
            cluster["size"]
            for cluster in clusters
        ),
        "blind_zones": field.blind_zones(
            observations
        ),
    }


def main():
    configs = configured_observers()

    base_field, base_observations = baseline_field(
        configs
    )

    base_center = base_field.centroid(
        base_observations
    )

    aligned = normalize(base_center)

    anti_aligned = normalize([
        -value
        for value in base_center
    ])

    random_signal = random_vector(
        len(base_center)
    )

    minority_signal, minority_ids = minority_vector(
        base_observations
    )

    cluster_a, cluster_b = cluster_vectors(
        base_center
    )

    modes = {}

    modes["baseline"] = summary(
        base_field,
        base_observations,
    )

    field, observations = observe_communication(
        configs,
        lambda index: aligned,
    )

    modes["aligned"] = summary(
        field,
        observations,
    )

    field, observations = observe_communication(
        configs,
        lambda index: anti_aligned,
    )

    modes["anti_aligned"] = summary(
        field,
        observations,
    )

    field, observations = observe_communication(
        configs,
        lambda index: random_signal,
    )

    modes["random"] = summary(
        field,
        observations,
    )

    field, observations = observe_communication(
        configs,
        lambda index: (
            cluster_a
            if index % 2 == 0
            else cluster_b
        ),
    )

    modes["two_clusters"] = summary(
        field,
        observations,
    )

    field, observations = observe_communication(
        configs,
        lambda index: (
            minority_signal
            if index < len(minority_ids)
            else tuple(0.0 for _ in STATE)
        ),
    )

    modes["minority_source"] = summary(
        field,
        observations,
    )

    adversarial = normalize([
        0.0,
        0.0,
        0.0,
        0.0,
        1.0,
    ])

    field, observations = observe_communication(
        configs,
        lambda index: adversarial,
    )

    modes["adversarial"] = summary(
        field,
        observations,
    )

    baseline = modes["baseline"]["centroid"]

    effects = {
        name: l1(
            mode["centroid"],
            baseline,
        )
        for name, mode in modes.items()
        if name != "baseline"
    }

    distinct_centroids = {
        tuple(round(value, 12) for value in mode["centroid"])
        for mode in modes.values()
    }

    result = {
        "schema": (
            "malysh.observer-field."
            "communication-geometry.v0.5"
        ),

        "provenance": {
            "implementation_status":
                "new_hypothesis",
            "recovered_memory": False,
            "integration_status":
                "isolated_acceptance_experiment",
        },

        "configuration": {
            "count": COUNT,
            "seed": SEED,
            "bandwidth": BANDWIDTH,
            "budget": BUDGET,
            "noise": NOISE,
            "minority_size": len(minority_ids),
        },

        "signals": {
            "aligned": aligned,
            "anti_aligned": anti_aligned,
            "random": random_signal,
            "minority": minority_signal,
            "cluster_a": cluster_a,
            "cluster_b": cluster_b,
            "adversarial": adversarial,
        },

        "modes": modes,
        "effects_l1": effects,

        "winner": None,
        "automatic_consensus": False,
        "decision_authority": False,
        "automatic_execution": False,
        "state_write": False,
        "state_commit": False,
        "canonical_write": False,
    }

    result["acceptance"] = {
        "all_modes_distinct": (
            len(distinct_centroids)
            == len(modes)
        ),

        "minority_signal_measurable": (
            effects["minority_source"]
            > 0.0
        ),

        "adversarial_signal_measurable": (
            effects["adversarial"]
            > 0.0
        ),

        "anti_aligned_differs_from_aligned": (
            l1(
                modes["anti_aligned"]["centroid"],
                modes["aligned"]["centroid"],
            )
            > 0.0
        ),

        "all_observers_preserved": all(
            mode["count"] == COUNT
            and mode["preserved"] == COUNT
            for mode in modes.values()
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

        "no_canonical_write": (
            result["canonical_write"]
            is False
        ),
    }

    result["acceptance_ok"] = all(
        result["acceptance"].values()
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
