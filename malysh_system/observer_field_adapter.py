#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Observer Field organ for Malysh.

Capabilities:
- observe;
- report;
- propose;
- request safe internal re-observation.

Boundaries:
- no unilateral execution;
- no canonical state mutation;
- no replacement of Human Layer branches;
- failure degrades to a report instead of stopping the caller.
"""

from copy import deepcopy
from collections.abc import Mapping, Sequence

from malysh_system.observer_field import (
    ObserverField,
    deterministic_configs,
)


SCHEMA = "malysh.observer-field.organ.v1"

AUTHORITY = {
    "decision_authority": False,
    "automatic_execution": False,
    "state_write": False,
    "state_commit": False,
    "canonical_write": False,
    "human_layer_write": False,
}


class ObserverFieldOrgan:

    def __init__(
        self,
        observer_count=100,
        seed=345,
        bandwidth=0.08,
        enabled=True,
    ):
        if observer_count <= 0:
            raise ValueError(
                "observer_count must be positive"
            )

        self.observer_count = int(observer_count)
        self.seed = int(seed)
        self.bandwidth = float(bandwidth)
        self.enabled = bool(enabled)

    @staticmethod
    def _vector(value, name):
        if (
            not isinstance(value, Sequence)
            or isinstance(
                value,
                (str, bytes, bytearray),
            )
        ):
            raise ValueError(
                f"{name} must be a numeric sequence"
            )

        vector = tuple(
            float(item)
            for item in value
        )

        if not vector:
            raise ValueError(
                f"{name} must not be empty"
            )

        return vector

    @staticmethod
    def _result(
        status,
        report=None,
        proposal=None,
        request=None,
        error=None,
    ):
        return {
            "schema": SCHEMA,
            "status": status,
            "report": report,
            "proposal": proposal,
            "request": request,
            "error": error,
            "winner": None,
            **AUTHORITY,
        }

    @staticmethod
    def _proposal(report):
        independent = report["independent"]
        connected = report["connected"]
        drift = report["effects"][
            "social_l1_drift"
        ]

        minority = []

        for cluster in independent["clusters"]:
            if cluster["minority_preserved"]:
                minority.append(
                    {
                        "cluster_id":
                            cluster["cluster_id"],

                        "mass":
                            cluster["mass"],

                        "centroid":
                            cluster["centroid"],

                        "observer_ids":
                            cluster["observer_ids"],
                    }
                )

        possible = []

        if drift > 0.0:
            possible.append(
                {
                    "kind":
                        "communication_effect",

                    "value":
                        drift,

                    "claim":
                        "communication changed "
                        "the observation field",
                }
            )

        if independent["blind_zones"]:
            possible.append(
                {
                    "kind":
                        "blind_zone",

                    "axes":
                        independent["blind_zones"],

                    "claim":
                        "some state axes received "
                        "low aggregate attention",
                }
            )

        return {
            "source": "observer_field",
            "status": "proposal",

            "primary_candidate": None,

            "possible_candidates": possible,

            "minority_signals": minority,

            "blind_zones":
                independent["blind_zones"],

            "communication_effect": {
                "l1_drift": drift,

                "independent_entropy":
                    independent["entropy"],

                "connected_entropy":
                    connected["entropy"],
            },

            "confidence":
                "observational_only",

            "provenance":
                report["provenance"],

            "may_replace_existing_branches":
                False,
        }

    @staticmethod
    def _request(proposal):
        reasons = []

        if proposal["blind_zones"]:
            reasons.append(
                "inspect_blind_zones"
            )

        if proposal["minority_signals"]:
            reasons.append(
                "preserve_and_recheck_"
                "minority_signals"
            )

        if (
            proposal["communication_effect"][
                "l1_drift"
            ]
            > 0.0
        ):
            reasons.append(
                "compare_independent_and_"
                "connected_fields"
            )

        return {
            "kind":
                "safe_internal_reobservation",

            "requested":
                bool(reasons),

            "reasons":
                reasons,

            "external_action":
                False,

            "canonical_write":
                False,
        }

    def observe(self, context):
        if not self.enabled:
            return self._result(
                "disabled"
            )

        try:
            local = deepcopy(context)

            if not isinstance(local, Mapping):
                raise ValueError(
                    "context must be a mapping"
                )

            state = self._vector(
                local.get("state"),
                "state",
            )

            salience = self._vector(
                local.get(
                    "external_salience",
                    [0.0] * len(state),
                ),
                "external_salience",
            )

            if len(salience) != len(state):
                raise ValueError(
                    "external_salience "
                    "dimension mismatch"
                )

            configs = deterministic_configs(
                self.observer_count,
                len(state),
            )

            field = ObserverField(
                seed=self.seed,
                bandwidth=self.bandwidth,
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

            report = field.analyse(
                independent,
                connected,
            )

            if not report["invariant_ok"]:
                raise RuntimeError(
                    "Observer Field "
                    "invariant failure"
                )

            proposal = self._proposal(
                report
            )

            request = self._request(
                proposal
            )

            return self._result(
                "ok",
                report=report,
                proposal=proposal,
                request=request,
            )

        except Exception as error:
            return self._result(
                "degraded",
                error={
                    "type":
                        type(error).__name__,

                    "message":
                        str(error),
                },
            )


def observe_context(context, **kwargs):
    """
    Functional entry point for Cognitive Flow
    and other Malysh organs.
    """

    organ = ObserverFieldOrgan(
        **kwargs
    )

    return organ.observe(
        context
    )
