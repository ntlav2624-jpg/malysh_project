#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Malysh Observer Field v0.1.

New isolated hypothesis, not recovered heritage.

Hard invariants:
- no winner
- no automatic consensus
- no decision authority
- no execution
- no state write
- no canonical write
- minority clusters are preserved
"""

from __future__ import annotations

from dataclasses import dataclass
from math import exp, log
from random import Random
from typing import Any, Iterable, Mapping, Sequence


SCHEMA = "malysh.observer-field.experiment.v0.1"

PROVENANCE = {
    "implementation_status": "new_hypothesis",
    "recovered_memory": False,
    "revisable": True,
    "integration_status": "isolated_experiment",
}


def authority_flags() -> dict[str, bool]:
    return {
        "decision_authority": False,
        "automatic_execution": False,
        "state_write": False,
        "state_commit": False,
        "canonical_write": False,
    }


@dataclass(frozen=True)
class ObserverConfig:
    observer_id: str
    perspective: float
    scale: float
    requirement: tuple[float, ...]
    salience_gain: float = 0.0
    communication_gain: float = 0.0
    noise: float = 0.0


@dataclass(frozen=True)
class Observation:
    observer_id: str
    focus: tuple[float, ...]
    evidence: tuple[float, ...]
    path: tuple[tuple[float, ...], ...]
    confidence: float
    unresolved: tuple[str, ...]


class ObserverField:
    """Build observation fields without choosing a winner."""

    def __init__(
        self,
        *,
        seed: int = 0,
        bandwidth: float = 0.15,
    ) -> None:
        if bandwidth <= 0.0:
            raise ValueError("bandwidth must be positive")

        self.random = Random(seed)
        self.bandwidth = float(bandwidth)

    @staticmethod
    def vector(
        values: Iterable[float],
    ) -> tuple[float, ...]:
        vector = tuple(float(value) for value in values)

        if not vector:
            raise ValueError("vector must not be empty")

        return vector

    @staticmethod
    def require_same_dimension(
        *vectors: Sequence[float],
    ) -> None:
        dimensions = {
            len(vector)
            for vector in vectors
        }

        if len(dimensions) != 1:
            raise ValueError("vector dimension mismatch")

    @staticmethod
    def softmax(
        values: Sequence[float],
    ) -> tuple[float, ...]:
        maximum = max(values)

        weights = [
            exp(value - maximum)
            for value in values
        ]

        total = sum(weights)

        return tuple(
            weight / total
            for weight in weights
        )

    def observe(
        self,
        state: Iterable[float],
        config: ObserverConfig,
        *,
        external_salience: Iterable[float] | None = None,
        communicated_focus: Iterable[float] | None = None,
    ) -> Observation:
        state_v = self.vector(state)
        requirement_v = self.vector(config.requirement)

        salience_v = self.vector(
            external_salience
            if external_salience is not None
            else [0.0] * len(state_v)
        )

        communication_v = self.vector(
            communicated_focus
            if communicated_focus is not None
            else [0.0] * len(state_v)
        )

        self.require_same_dimension(
            state_v,
            requirement_v,
            salience_v,
            communication_v,
        )

        evidence: list[float] = []

        for axis, state_value in enumerate(state_v):
            projection = state_value * config.scale

            requirement_term = requirement_v[axis]

            salience_term = (
                config.salience_gain
                * salience_v[axis]
            )

            communication_term = (
                config.communication_gain
                * communication_v[axis]
            )

            perspective_term = (
                ((axis + 1) * config.perspective)
                % 1.0
            )

            noise_term = self.random.gauss(
                0.0,
                config.noise,
            )

            evidence.append(
                projection
                + requirement_term
                + salience_term
                + communication_term
                + perspective_term
                + noise_term
            )

        focus = self.softmax(evidence)
        confidence = max(focus) - min(focus)

        unresolved = (
            ()
            if confidence > 0.05
            else ("diffuse_attention",)
        )

        return Observation(
            observer_id=config.observer_id,
            focus=focus,
            evidence=tuple(evidence),
            path=(
                state_v,
                tuple(evidence),
                focus,
            ),
            confidence=confidence,
            unresolved=unresolved,
        )

    def run_independent(
        self,
        state: Iterable[float],
        configs: Sequence[ObserverConfig],
        *,
        external_salience: Iterable[float] | None = None,
    ) -> list[Observation]:
        return [
            self.observe(
                state,
                config,
                external_salience=external_salience,
            )
            for config in configs
        ]

    @staticmethod
    def centroid(
        observations: Sequence[Observation],
    ) -> tuple[float, ...]:
        if not observations:
            return ()

        dimension = len(observations[0].focus)

        return tuple(
            sum(
                observation.focus[axis]
                for observation in observations
            )
            / len(observations)
            for axis in range(dimension)
        )

    def run_connected(
        self,
        state: Iterable[float],
        configs: Sequence[ObserverConfig],
        independent: Sequence[Observation],
        *,
        external_salience: Iterable[float] | None = None,
    ) -> list[Observation]:
        social_field = self.centroid(independent)

        return [
            self.observe(
                state,
                config,
                external_salience=external_salience,
                communicated_focus=social_field,
            )
            for config in configs
        ]

    @staticmethod
    def l1(
        left: Sequence[float],
        right: Sequence[float],
    ) -> float:
        if len(left) != len(right):
            raise ValueError("vector dimension mismatch")

        return sum(
            abs(a - b)
            for a, b in zip(left, right)
        )

    @staticmethod
    def entropy(
        vector: Sequence[float],
    ) -> float:
        return -sum(
            value * log(value)
            for value in vector
            if value > 0.0
        )

    def cluster(
        self,
        observations: Sequence[Observation],
    ) -> list[dict[str, Any]]:
        groups: list[list[Observation]] = []

        for observation in observations:
            for group in groups:
                distance = self.l1(
                    observation.focus,
                    self.centroid(group),
                )

                if distance <= self.bandwidth:
                    group.append(observation)
                    break
            else:
                groups.append([observation])

        total = max(1, len(observations))

        return [
            {
                "cluster_id": f"cluster_{index:04d}",
                "size": len(group),
                "mass": len(group) / total,
                "centroid": self.centroid(group),
                "observer_ids": [
                    item.observer_id
                    for item in group
                ],
                "minority_preserved": (
                    len(group) < total / 2
                ),
            }
            for index, group in enumerate(groups)
        ]

    def blind_zones(
        self,
        observations: Sequence[Observation],
        *,
        threshold: float = 0.05,
    ) -> list[int]:
        center = self.centroid(observations)

        return [
            axis
            for axis, weight in enumerate(center)
            if weight < threshold
        ]

    def analyse(
        self,
        independent: Sequence[Observation],
        connected: Sequence[Observation],
    ) -> dict[str, Any]:
        independent_center = self.centroid(independent)
        connected_center = self.centroid(connected)

        result: dict[str, Any] = {
            "schema": SCHEMA,
            "provenance": dict(PROVENANCE),

            "independent": {
                "count": len(independent),
                "centroid": independent_center,
                "entropy": self.entropy(
                    independent_center
                ),
                "clusters": self.cluster(independent),
                "blind_zones": self.blind_zones(
                    independent
                ),
            },

            "connected": {
                "count": len(connected),
                "centroid": connected_center,
                "entropy": self.entropy(
                    connected_center
                ),
                "clusters": self.cluster(connected),
                "blind_zones": self.blind_zones(
                    connected
                ),
            },

            "effects": {
                "social_l1_drift": self.l1(
                    independent_center,
                    connected_center,
                ),
                "winner": None,
                "automatic_consensus": False,
                "minority_clusters_preserved": True,
            },

            **authority_flags(),
        }

        result["invariants"] = validate_result(result)

        result["invariant_ok"] = all(
            result["invariants"].values()
        )

        return result


def validate_result(
    result: Mapping[str, Any],
) -> dict[str, bool]:
    provenance = result.get("provenance", {})
    effects = result.get("effects", {})

    return {
        "isolated_experiment": (
            provenance.get("integration_status")
            == "isolated_experiment"
        ),
        "new_hypothesis": (
            provenance.get("implementation_status")
            == "new_hypothesis"
        ),
        "not_recovered_heritage": (
            provenance.get("recovered_memory")
            is False
        ),
        "no_winner": (
            effects.get("winner")
            is None
        ),
        "no_automatic_consensus": (
            effects.get("automatic_consensus")
            is False
        ),
        "minority_preserved": (
            effects.get("minority_clusters_preserved")
            is True
        ),
        "no_decision_authority": (
            result.get("decision_authority")
            is False
        ),
        "no_execution": (
            result.get("automatic_execution")
            is False
        ),
        "no_state_write": (
            result.get("state_write")
            is False
        ),
        "no_state_commit": (
            result.get("state_commit")
            is False
        ),
        "no_canonical_write": (
            result.get("canonical_write")
            is False
        ),
    }


def deterministic_configs(
    count: int,
    dimension: int,
) -> list[ObserverConfig]:
    if count <= 0 or dimension <= 0:
        raise ValueError(
            "count and dimension must be positive"
        )

    return [
        ObserverConfig(
            observer_id=f"observer_{index:08d}",

            perspective=(
                (index % 997)
                / 997.0
            ),

            scale=(
                0.75
                + ((index * 17) % 101) / 202.0
            ),

            requirement=tuple(
                (
                    ((index + 1) * (axis + 3))
                    % 19
                )
                / 100.0
                for axis in range(dimension)
            ),

            salience_gain=(
                ((index * 7) % 13)
                / 20.0
            ),

            communication_gain=(
                ((index * 11) % 17)
                / 25.0
            ),

            noise=0.0,
        )
        for index in range(count)
    ]
