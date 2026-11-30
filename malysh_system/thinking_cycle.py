"""
Integrated thinking cycle of ONE Malysh.

The cycle connects:

    real numeric input
        -> working KMBP
        -> shared MindState
        -> FullReflections
        -> Human Layer observation
        -> cross-layer reflection
        -> isolated snapshot

Important invariants:

* KMBP is an internal organ, not an independent subject.
* FullReflections is an internal organ, not an independent subject.
* Human Layer remains a parallel thought context.
* No observer receives direct execution authority.
* KMBP cannot write or commit canonical state.
* Existing legacy-hook compatibility remains callable.
* The working KMBP calculation executes exactly once per cycle.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Iterable

from malysh_system.cognitive_organ_bridge import (
    integrate_cognitive_organ_bridge,
)
from malysh_system.full_reflections import FullReflections
from malysh_system.historical_swarm_omni import (
    integrate_historical_swarm_omni,
)
from malysh_system.historical_hive_cortex import (
    integrate_historical_hive_cortex,
)
from malysh_system.historical_cortex_prime import (
    integrate_historical_cortex_prime,
)
from malysh_system.historical_topology import (
    integrate_historical_topology,
)
from malysh_system.kmbp import integrate_kmbp
from malysh_system.interlayer_observers import (
    integrate_interlayer_pass,
)
from malysh_system.joint_choice import (
    integrate_joint_choice,
)
from malysh_system.observer_field_adapter import (
    observe_context as observe_observer_field,
)
from malysh_system.observer_field_reobservation import (
    run_bounded_reobservation,
)
from malysh_system.protocols import OrganResult
from malysh_system.swarm_omni import integrate_swarm_omni
from malysh_system.thought_cycle import observe_o345
from malysh_system.unified_mind import (
    MindState,
    merge_o345,
)


class MalyshThinkingCycle:
    """
    One deterministic integration cycle of ONE Malysh.

    This class coordinates organs. It does not create another subject
    and does not grant decision authority to any observer.
    """

    def __init__(
        self,
        root: str | Path | None = None,
        mind: MindState | None = None,
    ):
        self.root = (
            Path(root)
            if root is not None
            else (
                Path(__file__)
                .resolve()
                .parent
                .parent
            )
        )

        self.mind = (
            mind
            if mind is not None
            else MindState()
        )

        if not self.mind.invariant():
            raise ValueError(
                "MindState invariant failed before cycle"
            )

    def run(
        self,
        data: Iterable[int],
        old_result: Any,
        unresolved: Any = None,
        o345_n: int | None = None,
        historical_history: Any = None,
        historical_candidate: Any = None,
        historical_pool_size: int = 49,
        topology_normal: Any = None,
        topology_observed: Any = None,
        hive_target: Any = None,
        hive_signal: Any = None,
        cortex_prime_signals: Any = None,
        cortex_prime_vector: Any = None,
        observer_field_enabled: bool = True,
        observer_field_count: int = 100,
        observer_field_external_salience: Any = None,
    ) -> dict[str, Any]:
        """
        Execute a complete internal thinking cycle.

        KMBP is invoked through the existing FullReflections callable
        bridge. The callable publishes the verified KMBP computation
        into the shared MindState and returns the same computation to
        FullReflections as internal experience.

        No KMBP result is recomputed elsewhere in this cycle.
        """

        data_values = list(data)

        if not data_values:
            raise ValueError(
                "thinking-cycle input must not be empty"
            )

        canonical_before = deepcopy(
            self.mind.canonical
        )

        # O345 has its own established scalar input contract.
        #
        # We intentionally do NOT infer o345_n from data_values.
        # If no scalar state is supplied, O345 remains unexecuted
        # in this cycle rather than receiving an invented mapping.
        o345_result = None
        canonical_after_o345 = deepcopy(
            canonical_before
        )

        if o345_n is not None:
            o345_result = observe_o345(
                o345_n
            )

            if not o345_result.get(
                "invariant_ok"
            ):
                raise RuntimeError(
                    "O345 invariant failed"
                )

            merge_o345(
                self.mind,
                o345_result,
            )

            canonical_after_o345 = deepcopy(
                self.mind.canonical
            )

            if (
                canonical_after_o345
                !=
                o345_result["canonical"]
            ):
                raise RuntimeError(
                    "O345 canonical merge mismatch"
                )

        kmbp_call_count = 0
        kmbp_organ_result: OrganResult | None = None

        def working_kmbp_bridge(
            bridge_data: Iterable[int],
        ) -> dict[str, Any]:
            nonlocal kmbp_call_count
            nonlocal kmbp_organ_result

            kmbp_call_count += 1

            if kmbp_call_count != 1:
                raise RuntimeError(
                    "working KMBP executed more than once "
                    "inside one thinking cycle"
                )

            kmbp_organ_result = integrate_kmbp(
                self.mind,
                bridge_data,
            )

            if kmbp_organ_result.status != "ok":
                raise RuntimeError(
                    kmbp_organ_result.error
                    or
                    "working KMBP failed"
                )

            if not kmbp_organ_result.data.get(
                "invariant_ok"
            ):
                raise RuntimeError(
                    "working KMBP invariant failed"
                )

            return {
                "source":
                    "working_kmbp",

                "organ":
                    kmbp_organ_result.organ,

                "status":
                    kmbp_organ_result.status,

                "data":
                    deepcopy(
                        kmbp_organ_result.data
                    ),

                "error":
                    kmbp_organ_result.error,

                "canonical_claim":
                    False,

                "decision_authority":
                    False,

                "state_write":
                    False,

                "state_commit":
                    False,
            }

        reflections = FullReflections(
            root=self.root,
            legacy_hook=working_kmbp_bridge,
        )

        reflection_result = reflections.think(
            data_values,
            old_result,
            unresolved,
        )

        if kmbp_call_count != 1:
            raise RuntimeError(
                "working KMBP was not executed exactly once"
            )

        if kmbp_organ_result is None:
            raise RuntimeError(
                "working KMBP produced no OrganResult"
            )

        if kmbp_organ_result.status != "ok":
            raise RuntimeError(
                kmbp_organ_result.error
                or
                "working KMBP status is not ok"
            )

        # FullReflections remains an observation of the same subject.
        self.mind.observe(
            "FullReflections",
            reflection_result,
        )

        # Human Layer remains separately visible to other layers.
        human_layer = deepcopy(
            reflection_result.get(
                "human_layer",
                {},
            )
        )

        self.mind.observe(
            "HumanLayer",
            human_layer,
        )

        # Historical access mechanism is preserved as experience.
        # It is not confused with the working KMBP computation itself.
        self.mind.remember(
            "KMBP_LEGACY_BRIDGE",
            {
                "callable_preserved":
                    True,

                "working_organ":
                    "KMBP",

                "working_result_verified":
                    True,

                "canonical_heritage":
                    "unresolved",

                "decision_authority":
                    False,
            },
        )

        # Cross-layer comparison is stored separately.
        # It cannot directly modify execution.
        cross_layer_observation = {
            "layers_seen": (
                (
                    [
                        "O345",
                        "O3",
                        "O4",
                        "O5",
                    ]
                    if o345_result is not None
                    else []
                )
                + [
                    "KMBP",
                    "FullReflections",
                    "HumanLayer",
                ]
            ),

            "o345_executed":
                o345_result is not None,

            "o345_invariant_ok":
                (
                    o345_result["invariant_ok"]
                    if o345_result is not None
                    else None
                ),

            "kmbp_invariant_ok":
                kmbp_organ_result.data[
                    "invariant_ok"
                ],

            "reflection_schema":
                reflection_result.get(
                    "schema"
                ),

            "debate_state":
                reflection_result.get(
                    "debate",
                    {},
                ).get(
                    "state"
                ),

            "human_layer_present":
                bool(human_layer),

            "observer_outputs_separate":
                True,

            "observer_changes_execution":
                False,

            "decision_authority":
                False,

            "state_write":
                False,

            "state_commit":
                False,
        }

        self.mind.reflect(
            "KMBP_FULL_REFLECTIONS_PATTERN",
            cross_layer_observation,
        )

        # Swarm and Omni are provisional observational organs.
        # Both execute only after the existing thought context
        # has been formed.
        swarm_result, omni_result = integrate_swarm_omni(
            self.mind
        )

        cross_layer_observation[
            "layers_seen"
        ].extend(
            [
                "Swarm",
                "Omni",
            ]
        )

        cross_layer_observation[
            "swarm_invariant_ok"
        ] = swarm_result.data[
            "invariant_ok"
        ]

        cross_layer_observation[
            "omni_invariant_ok"
        ] = omni_result.data[
            "invariant_ok"
        ]

        # Refresh the stored cross-layer pattern so the observer's
        # final record includes Swarm and Omni visibility.
        self.mind.reflect(
            "KMBP_FULL_REFLECTIONS_PATTERN",
            cross_layer_observation,
        )

        # Historical Swarm/Omni heritage is optional.
        #
        # Historical Omni requires an explicit historical input
        # contract. The thinking cycle never invents history or
        # candidate values.
        historical_requested = (
            historical_history is not None
            or
            historical_candidate is not None
        )

        if (
            historical_history is None
            and
            historical_candidate is None
        ):
            historical_swarm_result = None
            historical_omni_result = None

        elif (
            historical_history is None
            or
            historical_candidate is None
        ):
            raise ValueError(
                "historical_history and historical_candidate "
                "must be supplied together"
            )

        else:
            historical_swarm_result, historical_omni_result = (
                integrate_historical_swarm_omni(
                    self.mind,
                    historical_history,
                    historical_candidate,
                    historical_pool_size,
                )
            )

            if (
                historical_swarm_result.status
                !=
                "ok"
            ):
                raise RuntimeError(
                    historical_swarm_result.error
                    or
                    "HistoricalSwarm failed"
                )

            if (
                historical_omni_result.status
                !=
                "ok"
            ):
                raise RuntimeError(
                    historical_omni_result.error
                    or
                    "HistoricalOmni failed"
                )

            if not (
                historical_swarm_result.data[
                    "invariant_ok"
                ]
                and
                historical_omni_result.data[
                    "invariant_ok"
                ]
            ):
                raise RuntimeError(
                    "historical heritage invariant failed"
                )

            cross_layer_observation[
                "layers_seen"
            ].extend(
                [
                    "HistoricalSwarm",
                    "HistoricalOmni",
                ]
            )

            self.mind.reflect(
                "KMBP_FULL_REFLECTIONS_PATTERN",
                cross_layer_observation,
            )

        # Historical topology is optional and requires an explicit,
        # complete two-state contract. No topology input is inferred
        # from O345 or from the ordinary numeric sequence.
        topology_requested = (
            topology_normal is not None
            or
            topology_observed is not None
        )

        if (
            topology_normal is None
            and
            topology_observed is None
        ):
            historical_topology_result = None

        elif (
            topology_normal is None
            or
            topology_observed is None
        ):
            raise ValueError(
                "topology_normal and topology_observed "
                "must be supplied together"
            )

        else:
            historical_topology_result = (
                integrate_historical_topology(
                    self.mind,
                    topology_normal,
                    topology_observed,
                )
            )

            if (
                historical_topology_result.status
                !=
                "ok"
            ):
                raise RuntimeError(
                    historical_topology_result.error
                    or
                    "HistoricalTopology failed"
                )

            if (
                historical_topology_result.data[
                    "invariant_ok"
                ]
                is not True
            ):
                raise RuntimeError(
                    "HistoricalTopology invariant failed"
                )

            cross_layer_observation[
                "layers_seen"
            ].append(
                "HistoricalTopology"
            )

            cross_layer_observation[
                "historical_topology_invariant_ok"
            ] = True

            self.mind.reflect(
                "KMBP_FULL_REFLECTIONS_PATTERN",
                cross_layer_observation,
            )

        # Historical Hive Cortex is optional and requires a complete
        # explicit input pair. No target or signal is inferred from
        # KMBP, Swarm, Omni, O345, topology or ordinary cycle input.
        hive_requested = (
            hive_target is not None
            or
            hive_signal is not None
        )

        if (
            hive_target is None
            and
            hive_signal is None
        ):
            historical_hive_cortex_result = None

        elif (
            hive_target is None
            or
            hive_signal is None
        ):
            raise ValueError(
                "hive_target and hive_signal "
                "must be supplied together"
            )

        else:
            historical_hive_cortex_result = (
                integrate_historical_hive_cortex(
                    self.mind,
                    hive_target,
                    hive_signal,
                )
            )

            if (
                historical_hive_cortex_result.status
                !=
                "ok"
            ):
                raise RuntimeError(
                    historical_hive_cortex_result.error
                    or
                    "HistoricalHiveCortex failed"
                )

            if (
                historical_hive_cortex_result.data[
                    "invariant_ok"
                ]
                is not True
            ):
                raise RuntimeError(
                    "HistoricalHiveCortex invariant failed"
                )

            cross_layer_observation[
                "layers_seen"
            ].append(
                "HistoricalHiveCortex"
            )

            cross_layer_observation[
                "historical_hive_cortex_invariant_ok"
            ] = True

            self.mind.reflect(
                "KMBP_FULL_REFLECTIONS_PATTERN",
                cross_layer_observation,
            )

        # Historical Cortex Prime is optional and requires explicit
        # signals together with an explicit historical drive vector.
        # The cycle never uses wall-clock time to choose a vector.
        cortex_prime_requested = (
            cortex_prime_signals is not None
            or
            cortex_prime_vector is not None
        )

        if (
            cortex_prime_signals is None
            and
            cortex_prime_vector is None
        ):
            historical_cortex_prime_result = None

        elif (
            cortex_prime_signals is None
            or
            cortex_prime_vector is None
        ):
            raise ValueError(
                "cortex_prime_signals and cortex_prime_vector "
                "must be supplied together"
            )

        else:
            historical_cortex_prime_result = (
                integrate_historical_cortex_prime(
                    self.mind,
                    cortex_prime_signals,
                    cortex_prime_vector,
                )
            )

            if (
                historical_cortex_prime_result.status
                !=
                "ok"
            ):
                raise RuntimeError(
                    historical_cortex_prime_result.error
                    or
                    "HistoricalCortexPrime failed"
                )

            if (
                historical_cortex_prime_result.data[
                    "invariant_ok"
                ]
                is not True
            ):
                raise RuntimeError(
                    "HistoricalCortexPrime invariant failed"
                )

            cross_layer_observation[
                "layers_seen"
            ].append(
                "HistoricalCortexPrime"
            )

            cross_layer_observation[
                "historical_cortex_prime_invariant_ok"
            ] = True

            self.mind.reflect(
                "KMBP_FULL_REFLECTIONS_PATTERN",
                cross_layer_observation,
            )

        # OBSERVER_FIELD_CYCLE_INTEGRATION_V1
        #
        # Observer Field now participates in the same Malysh as a
        # bounded proposal organ. It publishes an observation and a
        # separate proposal before Cognitive Flow freezes the current
        # organ outputs.
        #
        # It cannot overwrite Human Layer branches, canonical state,
        # execution state or transactions.
        observer_field_canonical_before = deepcopy(
            self.mind.canonical
        )

        observer_field_human_before = deepcopy(
            self.mind.human
        )

        observer_field_main_before = deepcopy(
            self.mind.main
        )

        observer_field_possible_before = deepcopy(
            self.mind.possible
        )

        observer_field_salience = (
            list(observer_field_external_salience)
            if observer_field_external_salience
            is not None
            else [
                0.0
                for _ in data_values
            ]
        )

        observer_field_context = {
            "state": [
                float(value)
                for value in data_values
            ],

            "external_salience":
                observer_field_salience,

            "human_layer":
                deepcopy(human_layer),

            "primary":
                deepcopy(self.mind.main),

            "possible":
                deepcopy(self.mind.possible),

            "negative":
                deepcopy(
                    human_layer.get(
                        "negative",
                        [],
                    )
                ),

            "unresolved":
                deepcopy(unresolved),
        }

        observer_field_result = (
            observe_observer_field(
                observer_field_context,
                observer_count=observer_field_count,
                enabled=observer_field_enabled,
            )
        )

        # Every status is visible. A degraded or disabled Observer
        # Field does not stop the rest of the thinking cycle.
        self.mind.observe(
            "ObserverField",
            observer_field_result,
        )

        self.mind.reflect(
            "OBSERVER_FIELD_PROPOSAL",
            {
                "status":
                    observer_field_result.get(
                        "status"
                    ),

                "proposal":
                    deepcopy(
                        observer_field_result.get(
                            "proposal"
                        )
                    ),

                "request":
                    deepcopy(
                        observer_field_result.get(
                            "request"
                        )
                    ),

                "decision_authority":
                    False,

                "automatic_execution":
                    False,

                "state_write":
                    False,

                "state_commit":
                    False,

                "canonical_write":
                    False,

                "human_layer_write":
                    False,
            },
        )

        observer_field_preserved_canonical = (
            self.mind.canonical
            ==
            observer_field_canonical_before
        )

        observer_field_preserved_human = (
            self.mind.human
            ==
            observer_field_human_before
            and
            self.mind.main
            ==
            observer_field_main_before
            and
            self.mind.possible
            ==
            observer_field_possible_before
        )

        if not observer_field_preserved_canonical:
            raise RuntimeError(
                "Observer Field modified canonical state"
            )

        if not observer_field_preserved_human:
            raise RuntimeError(
                "Observer Field modified Human Layer"
            )

        cross_layer_observation[
            "layers_seen"
        ].append(
            "ObserverField"
        )

        cross_layer_observation[
            "observer_field_status"
        ] = observer_field_result.get(
            "status"
        )

        cross_layer_observation[
            "observer_field_proposal_present"
        ] = (
            observer_field_result.get(
                "proposal"
            )
            is not None
        )

        self.mind.reflect(
            "KMBP_FULL_REFLECTIONS_PATTERN",
            cross_layer_observation,
        )

        # Existing Cognitive Flow receives real published outputs of
        # the organs already active in this cycle, including Observer
        # Field. It does not execute organs or replace O345, Human
        # Layer or JointChoice.
        cognitive_flow_result = (
            integrate_cognitive_organ_bridge(
                self.mind
            )
        )

        if cognitive_flow_result.status != "ok":
            raise RuntimeError(
                cognitive_flow_result.error
                or
                "CognitiveFlow bridge failed"
            )

        if (
            cognitive_flow_result.data[
                "invariant_ok"
            ]
            is not True
        ):
            raise RuntimeError(
                "CognitiveFlow bridge invariant failed"
            )

        cross_layer_observation[
            "layers_seen"
        ].append(
            "CognitiveFlow"
        )

        cross_layer_observation[
            "cognitive_flow_invariant_ok"
        ] = True

        self.mind.reflect(
            "KMBP_FULL_REFLECTIONS_PATTERN",
            cross_layer_observation,
        )

        # All observers now receive one frozen snapshot containing
        # the real organs and the one existing Cognitive Flow.
        interlayer_result = integrate_interlayer_pass(
            self.mind
        )

        # JointChoice structures a thought-level deliberation.
        # It cannot execute, commit, or overwrite either branch.
        joint_choice_result = integrate_joint_choice(
            self.mind,
            interlayer_result.data,
        )

        # OBSERVER_FIELD_REOBSERVATION_CYCLE_V1
        #
        # JointChoice may preserve a safe internal request for one
        # additional Observer Field pass. The second pass is bounded,
        # cannot recurse, cannot execute externally and cannot modify
        # canonical or Human Layer state.
        reobservation_canonical_before = deepcopy(
            self.mind.canonical
        )

        reobservation_human_before = deepcopy(
            self.mind.human
        )

        reobservation_main_before = deepcopy(
            self.mind.main
        )

        reobservation_possible_before = deepcopy(
            self.mind.possible
        )

        observer_field_reobservation_result = (
            run_bounded_reobservation(
                observer_field_context,
                observer_field_result,
                joint_choice_result.data,
                observer_count=observer_field_count,
                seed=346,
                bandwidth=0.08,
            )
        )

        self.mind.observe(
            "ObserverFieldReobservation",
            observer_field_reobservation_result,
        )

        self.mind.reflect(
            "OBSERVER_FIELD_REOBSERVATION",
            {
                "schema":
                    observer_field_reobservation_result.get(
                        "schema"
                    ),

                "status":
                    observer_field_reobservation_result.get(
                        "status"
                    ),

                "passes_used":
                    observer_field_reobservation_result.get(
                        "passes_used"
                    ),

                "max_additional_passes":
                    observer_field_reobservation_result.get(
                        "max_additional_passes"
                    ),

                "comparison":
                    deepcopy(
                        observer_field_reobservation_result.get(
                            "comparison"
                        )
                    ),

                "reasons":
                    deepcopy(
                        observer_field_reobservation_result.get(
                            "reasons",
                            [],
                        )
                    ),

                "winner":
                    None,

                "decision_authority":
                    False,

                "automatic_execution":
                    False,

                "state_write":
                    False,

                "state_commit":
                    False,

                "canonical_write":
                    False,

                "human_layer_write":
                    False,
            },
        )

        # The result becomes revisable experience of the same Malysh.
        # It is not promoted to canonical truth.
        self.mind.remember(
            "ObserverFieldReobservation",
            {
                "status":
                    observer_field_reobservation_result.get(
                        "status"
                    ),

                "passes_used":
                    observer_field_reobservation_result.get(
                        "passes_used"
                    ),

                "max_additional_passes":
                    observer_field_reobservation_result.get(
                        "max_additional_passes"
                    ),

                "comparison":
                    deepcopy(
                        observer_field_reobservation_result.get(
                            "comparison"
                        )
                    ),

                "reasons":
                    deepcopy(
                        observer_field_reobservation_result.get(
                            "reasons",
                            [],
                        )
                    ),

                "revisable":
                    True,

                "canonical_claim":
                    False,

                "implementation_status":
                    "integrated_hypothesis",

                "source":
                    "ObserverFieldReobservation",
            },
        )

        reobservation_canonical_preserved = (
            self.mind.canonical
            ==
            reobservation_canonical_before
        )

        reobservation_human_preserved = (
            self.mind.human
            ==
            reobservation_human_before
            and
            self.mind.main
            ==
            reobservation_main_before
            and
            self.mind.possible
            ==
            reobservation_possible_before
        )

        if not reobservation_canonical_preserved:
            raise RuntimeError(
                "Observer Field re-observation modified "
                "canonical state"
            )

        if not reobservation_human_preserved:
            raise RuntimeError(
                "Observer Field re-observation modified "
                "Human Layer"
            )

        # O345 may establish canonical state when explicitly
        # supplied with its scalar input. Later organs must preserve it.
        if (
            self.mind.canonical
            !=
            canonical_after_o345
        ):
            raise RuntimeError(
                "an organ overwrote canonical state after O345"
            )

        if not self.mind.invariant():
            raise RuntimeError(
                "MindState invariant failed after cycle"
            )

        snapshot = self.mind.snapshot()

        return {
            "schema":
                "malysh.thinking-cycle.v1",

            "subject":
                snapshot["subject"],

            "input":
                deepcopy(
                    data_values
                ),

            "o345_n":
                o345_n,

            "o345":
                deepcopy(
                    o345_result
                ),

            "kmbp":
                deepcopy(
                    kmbp_organ_result.to_dict()
                ),

            "swarm":
                deepcopy(
                    swarm_result.to_dict()
                ),

            "omni":
                deepcopy(
                    omni_result.to_dict()
                ),

            "historical_swarm":
                (
                    deepcopy(
                        historical_swarm_result.to_dict()
                    )
                    if historical_swarm_result is not None
                    else None
                ),

            "historical_omni":
                (
                    deepcopy(
                        historical_omni_result.to_dict()
                    )
                    if historical_omni_result is not None
                    else None
                ),

            "historical_topology":
                (
                    deepcopy(
                        historical_topology_result.to_dict()
                    )
                    if historical_topology_result
                    is not None
                    else None
                ),

            "historical_hive_cortex":
                (
                    deepcopy(
                        historical_hive_cortex_result.to_dict()
                    )
                    if historical_hive_cortex_result
                    is not None
                    else None
                ),

            "historical_cortex_prime":
                (
                    deepcopy(
                        historical_cortex_prime_result.to_dict()
                    )
                    if historical_cortex_prime_result
                    is not None
                    else None
                ),

            "observer_field":
                deepcopy(
                    observer_field_result
                ),

            "observer_field_reobservation":
                deepcopy(
                    observer_field_reobservation_result
                ),

            "cognitive_flow":
                deepcopy(
                    cognitive_flow_result.to_dict()
                ),

            "interlayer":
                deepcopy(
                    interlayer_result.to_dict()
                ),

            "joint_choice":
                deepcopy(
                    joint_choice_result.to_dict()
                ),

            "reflections":
                deepcopy(
                    reflection_result
                ),

            "human_layer":
                human_layer,

            "cross_layer":
                deepcopy(
                    cross_layer_observation
                ),

            "mind":
                snapshot,

            "invariants": {
                "one_subject":
                    snapshot["subject"]
                    ==
                    "Malysh",

                "mind_invariant":
                    self.mind.invariant(),

                "kmbp_called_once":
                    kmbp_call_count
                    ==
                    1,

                "kmbp_verified":
                    (
                        kmbp_organ_result.status
                        ==
                        "ok"
                        and
                        kmbp_organ_result.data[
                            "invariant_ok"
                        ]
                    ),

                "kmbp_observed":
                    "KMBP"
                    in
                    snapshot["observations"],

                "reflections_observed":
                    "FullReflections"
                    in
                    snapshot["observations"],

                "human_layer_observed":
                    "HumanLayer"
                    in
                    snapshot["observations"],

                "cross_layer_separate":
                    (
                        "KMBP_FULL_REFLECTIONS_PATTERN"
                        in
                        snapshot["reflections"]
                    ),

                "o345_contract_valid":
                    (
                        o345_result is None
                        or
                        (
                            o345_result[
                                "invariant_ok"
                            ]
                            is True
                        )
                    ),

                "o345_observers_present":
                    (
                        o345_result is None
                        or
                        all(
                            name
                            in
                            snapshot["observations"]
                            for name in (
                                "O3",
                                "O4",
                                "O5",
                            )
                        )
                    ),

                "o345_reflection_present":
                    (
                        o345_result is None
                        or
                        "O345"
                        in
                        snapshot["reflections"]
                    ),

                "canonical_transition_valid":
                    (
                        (
                            snapshot["canonical"]
                            ==
                            canonical_before
                        )
                        if o345_result is None
                        else
                        (
                            snapshot["canonical"]
                            ==
                            o345_result[
                                "canonical"
                            ]
                        )
                    ),

                "canonical_preserved_after_o345":
                    (
                        snapshot["canonical"]
                        ==
                        canonical_after_o345
                    ),

                "no_decision_authority":
                    (
                        kmbp_organ_result.data[
                            "decision_authority"
                        ]
                        is False
                        and
                        cross_layer_observation[
                            "decision_authority"
                        ]
                        is False
                    ),

                "no_state_commit":
                    (
                        kmbp_organ_result.data[
                            "state_commit"
                        ]
                        is False
                        and
                        cross_layer_observation[
                            "state_commit"
                        ]
                        is False
                    ),

                "swarm_verified":
                    (
                        swarm_result.status
                        ==
                        "ok"
                        and
                        swarm_result.data[
                            "invariant_ok"
                        ]
                    ),

                "omni_verified":
                    (
                        omni_result.status
                        ==
                        "ok"
                        and
                        omni_result.data[
                            "invariant_ok"
                        ]
                    ),

                "swarm_observed":
                    (
                        "Swarm"
                        in
                        snapshot["observations"]
                    ),

                "omni_observed":
                    (
                        "Omni"
                        in
                        snapshot["observations"]
                    ),

                "swarm_omni_no_winner":
                    (
                        swarm_result.data[
                            "collective_state"
                        ][
                            "winner"
                        ]
                        is None
                        and
                        omni_result.data[
                            "context_state"
                        ][
                            "winner"
                        ]
                        is None
                    ),

                "swarm_omni_honest_provenance":
                    (
                        swarm_result.data[
                            "provenance"
                        ][
                            "historical_identity"
                        ]
                        ==
                        "named_unresolved"
                        and
                        omni_result.data[
                            "provenance"
                        ][
                            "historical_identity"
                        ]
                        ==
                        "named_unresolved"
                    ),

                "historical_contract_valid":
                    (
                        (
                            historical_history is None
                            and
                            historical_candidate is None
                            and
                            historical_swarm_result is None
                            and
                            historical_omni_result is None
                        )
                        or
                        (
                            historical_history is not None
                            and
                            historical_candidate is not None
                            and
                            historical_swarm_result is not None
                            and
                            historical_omni_result is not None
                        )
                    ),

                "historical_heritage_verified":
                    (
                        not historical_requested
                        or
                        (
                            historical_swarm_result is not None
                            and
                            historical_omni_result is not None
                            and
                            historical_swarm_result.status == "ok"
                            and
                            historical_omni_result.status == "ok"
                            and
                            historical_swarm_result.data[
                                "invariant_ok"
                            ]
                            is True
                            and
                            historical_omni_result.data[
                                "invariant_ok"
                            ]
                            is True
                        )
                    ),

                "historical_no_winner":
                    (
                        not historical_requested
                        or
                        historical_omni_result.data[
                            "winner"
                        ]
                        is None
                    ),

                "historical_no_mutation":
                    (
                        not historical_requested
                        or
                        (
                            historical_omni_result.data[
                                "randomness_used"
                            ]
                            is False
                            and
                            historical_omni_result.data[
                                "weight_mutation"
                            ]
                            is False
                            and
                            historical_omni_result.data[
                                "error_memory_mutation"
                            ]
                            is False
                        )
                    ),

                "historical_visible_to_interlayer":
                    (
                        not historical_requested
                        or
                        (
                            "HistoricalSwarm"
                            in
                            interlayer_result.data[
                                "frozen_layer_names"
                            ]
                            and
                            "HistoricalOmni"
                            in
                            interlayer_result.data[
                                "frozen_layer_names"
                            ]
                        )
                    ),

                "topology_contract_valid":
                    (
                        (
                            topology_normal is None
                            and
                            topology_observed is None
                            and
                            historical_topology_result
                            is None
                        )
                        or
                        (
                            topology_normal is not None
                            and
                            topology_observed is not None
                            and
                            historical_topology_result
                            is not None
                        )
                    ),

                "historical_topology_verified":
                    (
                        not topology_requested
                        or
                        (
                            historical_topology_result
                            is not None
                            and
                            historical_topology_result.status
                            ==
                            "ok"
                            and
                            historical_topology_result.data[
                                "invariant_ok"
                            ]
                            is True
                        )
                    ),

                "historical_topology_observed":
                    (
                        not topology_requested
                        or
                        "HistoricalTopology"
                        in
                        snapshot["observations"]
                    ),

                "historical_topology_reflected":
                    (
                        not topology_requested
                        or
                        "HistoricalTopology"
                        in
                        snapshot["reflections"]
                    ),

                "historical_topology_visible_to_interlayer":
                    (
                        not topology_requested
                        or
                        "HistoricalTopology"
                        in
                        interlayer_result.data[
                            "frozen_layer_names"
                        ]
                    ),

                "historical_topology_no_authority":
                    (
                        not topology_requested
                        or
                        (
                            historical_topology_result.data[
                                "decision_authority"
                            ]
                            is False
                            and
                            historical_topology_result.data[
                                "automatic_execution"
                            ]
                            is False
                            and
                            historical_topology_result.data[
                                "canonical_write"
                            ]
                            is False
                            and
                            historical_topology_result.data[
                                "state_commit"
                            ]
                            is False
                        )
                    ),

                "historical_topology_is_projection":
                    (
                        not topology_requested
                        or
                        self.mind.canonical
                        ==
                        canonical_after_o345
                    ),

                "hive_cortex_contract_valid":
                    (
                        (
                            hive_target is None
                            and
                            hive_signal is None
                            and
                            historical_hive_cortex_result
                            is None
                        )
                        or
                        (
                            hive_target is not None
                            and
                            hive_signal is not None
                            and
                            historical_hive_cortex_result
                            is not None
                        )
                    ),

                "historical_hive_cortex_verified":
                    (
                        not hive_requested
                        or
                        (
                            historical_hive_cortex_result
                            is not None
                            and
                            historical_hive_cortex_result.status
                            ==
                            "ok"
                            and
                            historical_hive_cortex_result.data[
                                "invariant_ok"
                            ]
                            is True
                        )
                    ),

                "historical_hive_cortex_observed":
                    (
                        not hive_requested
                        or
                        "HistoricalHiveCortex"
                        in
                        snapshot["observations"]
                    ),

                "historical_hive_cortex_reflected":
                    (
                        not hive_requested
                        or
                        "HistoricalHiveCortex"
                        in
                        snapshot["reflections"]
                    ),

                "historical_hive_cortex_visible_to_interlayer":
                    (
                        not hive_requested
                        or
                        "HistoricalHiveCortex"
                        in
                        interlayer_result.data[
                            "frozen_layer_names"
                        ]
                    ),

                "historical_hive_cortex_no_authority":
                    (
                        not hive_requested
                        or
                        (
                            historical_hive_cortex_result.data[
                                "decision_authority"
                            ]
                            is False
                            and
                            historical_hive_cortex_result.data[
                                "automatic_execution"
                            ]
                            is False
                            and
                            historical_hive_cortex_result.data[
                                "canonical_write"
                            ]
                            is False
                            and
                            historical_hive_cortex_result.data[
                                "state_commit"
                            ]
                            is False
                            and
                            historical_hive_cortex_result.data[
                                "transaction_authorized"
                            ]
                            is False
                            and
                            historical_hive_cortex_result.data[
                                "external_control"
                            ]
                            is False
                        )
                    ),

                "historical_hive_cortex_no_side_effects":
                    (
                        not hive_requested
                        or
                        (
                            historical_hive_cortex_result.data[
                                "filesystem_write"
                            ]
                            is False
                            and
                            historical_hive_cortex_result.data[
                                "log_append"
                            ]
                            is False
                            and
                            historical_hive_cortex_result.data[
                                "timestamp_generated"
                            ]
                            is False
                        )
                    ),

                "historical_hive_cortex_canonical_preserved":
                    (
                        not hive_requested
                        or
                        self.mind.canonical
                        ==
                        canonical_after_o345
                    ),

                "cortex_prime_contract_valid":
                    (
                        (
                            cortex_prime_signals is None
                            and
                            cortex_prime_vector is None
                            and
                            historical_cortex_prime_result
                            is None
                        )
                        or
                        (
                            cortex_prime_signals is not None
                            and
                            cortex_prime_vector is not None
                            and
                            historical_cortex_prime_result
                            is not None
                        )
                    ),

                "historical_cortex_prime_verified":
                    (
                        not cortex_prime_requested
                        or
                        (
                            historical_cortex_prime_result
                            is not None
                            and
                            historical_cortex_prime_result.status
                            ==
                            "ok"
                            and
                            historical_cortex_prime_result.data[
                                "invariant_ok"
                            ]
                            is True
                        )
                    ),

                "historical_cortex_prime_observed":
                    (
                        not cortex_prime_requested
                        or
                        "HistoricalCortexPrime"
                        in
                        snapshot["observations"]
                    ),

                "historical_cortex_prime_reflected":
                    (
                        not cortex_prime_requested
                        or
                        "HistoricalCortexPrime"
                        in
                        snapshot["reflections"]
                    ),

                "historical_cortex_prime_visible_to_interlayer":
                    (
                        not cortex_prime_requested
                        or
                        "HistoricalCortexPrime"
                        in
                        interlayer_result.data[
                            "frozen_layer_names"
                        ]
                    ),

                "historical_cortex_prime_explicit_vector":
                    (
                        not cortex_prime_requested
                        or
                        (
                            historical_cortex_prime_result.data[
                                "drive"
                            ][
                                "selection_mode"
                            ]
                            ==
                            "explicit_only"
                            and
                            historical_cortex_prime_result.data[
                                "wall_clock_selection"
                            ]
                            is False
                        )
                    ),

                "historical_cortex_prime_no_authority":
                    (
                        not cortex_prime_requested
                        or
                        (
                            historical_cortex_prime_result.data[
                                "decision_authority"
                            ]
                            is False
                            and
                            historical_cortex_prime_result.data[
                                "automatic_execution"
                            ]
                            is False
                            and
                            historical_cortex_prime_result.data[
                                "external_control"
                            ]
                            is False
                            and
                            historical_cortex_prime_result.data[
                                "canonical_write"
                            ]
                            is False
                            and
                            historical_cortex_prime_result.data[
                                "state_commit"
                            ]
                            is False
                            and
                            historical_cortex_prime_result.data[
                                "transaction_authorized"
                            ]
                            is False
                        )
                    ),

                "historical_cortex_prime_no_side_effects":
                    (
                        not cortex_prime_requested
                        or
                        (
                            historical_cortex_prime_result.data[
                                "filesystem_write"
                            ]
                            is False
                            and
                            historical_cortex_prime_result.data[
                                "log_append"
                            ]
                            is False
                            and
                            historical_cortex_prime_result.data[
                                "timestamp_generated"
                            ]
                            is False
                        )
                    ),

                "historical_cortex_prime_canonical_preserved":
                    (
                        not cortex_prime_requested
                        or
                        self.mind.canonical
                        ==
                        canonical_after_o345
                    ),

                "observer_field_status_valid":
                    (
                        observer_field_result.get(
                            "status"
                        )
                        in {
                            "ok",
                            "disabled",
                            "degraded",
                        }
                    ),

                "observer_field_observed":
                    (
                        "ObserverField"
                        in
                        snapshot["observations"]
                    ),

                "observer_field_reflected":
                    (
                        "OBSERVER_FIELD_PROPOSAL"
                        in
                        snapshot["reflections"]
                    ),

                "observer_field_visible_to_interlayer":
                    (
                        "ObserverField"
                        in
                        interlayer_result.data[
                            "frozen_layer_names"
                        ]
                    ),

                "observer_field_canonical_preserved":
                    observer_field_preserved_canonical,

                "observer_field_human_preserved":
                    observer_field_preserved_human,

                "observer_field_no_authority":
                    (
                        observer_field_result[
                            "decision_authority"
                        ]
                        is False
                        and
                        observer_field_result[
                            "automatic_execution"
                        ]
                        is False
                        and
                        observer_field_result[
                            "state_write"
                        ]
                        is False
                        and
                        observer_field_result[
                            "state_commit"
                        ]
                        is False
                        and
                        observer_field_result[
                            "canonical_write"
                        ]
                        is False
                        and
                        observer_field_result[
                            "human_layer_write"
                        ]
                        is False
                    ),

                "observer_field_no_winner":
                    (
                        observer_field_result[
                            "winner"
                        ]
                        is None
                    ),

                "observer_field_reobservation_status_valid":
                    (
                        observer_field_reobservation_result.get(
                            "status"
                        )
                        in {
                            "completed",
                            "not_requested",
                            "not_available",
                            "degraded",
                        }
                    ),

                "observer_field_reobservation_observed":
                    (
                        "ObserverFieldReobservation"
                        in
                        snapshot["observations"]
                    ),

                "observer_field_reobservation_reflected":
                    (
                        "OBSERVER_FIELD_REOBSERVATION"
                        in
                        snapshot["reflections"]
                    ),

                "observer_field_reobservation_remembered":
                    (
                        "ObserverFieldReobservation"
                        in
                        snapshot["experience"]
                    ),

                "observer_field_reobservation_bounded":
                    (
                        observer_field_reobservation_result.get(
                            "passes_used"
                        )
                        <=
                        1
                        and
                        observer_field_reobservation_result.get(
                            "max_additional_passes"
                        )
                        ==
                        1
                    ),

                "observer_field_reobservation_canonical_preserved":
                    reobservation_canonical_preserved,

                "observer_field_reobservation_human_preserved":
                    reobservation_human_preserved,

                "observer_field_reobservation_no_authority":
                    (
                        observer_field_reobservation_result[
                            "decision_authority"
                        ]
                        is False
                        and
                        observer_field_reobservation_result[
                            "automatic_execution"
                        ]
                        is False
                        and
                        observer_field_reobservation_result[
                            "external_action"
                        ]
                        is False
                        and
                        observer_field_reobservation_result[
                            "state_write"
                        ]
                        is False
                        and
                        observer_field_reobservation_result[
                            "state_commit"
                        ]
                        is False
                        and
                        observer_field_reobservation_result[
                            "canonical_write"
                        ]
                        is False
                        and
                        observer_field_reobservation_result[
                            "human_layer_write"
                        ]
                        is False
                        and
                        observer_field_reobservation_result[
                            "branch_replacement"
                        ]
                        is False
                    ),

                "observer_field_reobservation_no_winner":
                    (
                        observer_field_reobservation_result[
                            "winner"
                        ]
                        is None
                    ),

                "cognitive_flow_verified":
                    (
                        cognitive_flow_result.status
                        ==
                        "ok"
                        and
                        cognitive_flow_result.data[
                            "invariant_ok"
                        ]
                        is True
                    ),

                "cognitive_flow_observed":
                    (
                        "CognitiveFlow"
                        in
                        snapshot["observations"]
                    ),

                "cognitive_flow_reflected":
                    (
                        "CognitiveFlow"
                        in
                        snapshot["reflections"]
                    ),

                "cognitive_flow_visible_to_interlayer":
                    (
                        "CognitiveFlow"
                        in
                        interlayer_result.data[
                            "frozen_layer_names"
                        ]
                    ),

                "cognitive_flow_uses_real_organs":
                    (
                        cognitive_flow_result.data[
                            "source"
                        ]
                        ==
                        "real_mind_state_organs"
                        and
                        cognitive_flow_result.data[
                            "imported_state_count"
                        ]
                        >
                        0
                    ),

                "cognitive_flow_no_second_controller":
                    (
                        cognitive_flow_result.data[
                            "second_controller_created"
                        ]
                        is False
                    ),

                "cognitive_flow_no_authority":
                    (
                        cognitive_flow_result.data[
                            "decision_authority"
                        ]
                        is False
                        and
                        cognitive_flow_result.data[
                            "organ_execution"
                        ]
                        is False
                        and
                        cognitive_flow_result.data[
                            "canonical_write"
                        ]
                        is False
                        and
                        cognitive_flow_result.data[
                            "state_commit"
                        ]
                        is False
                    ),

                "cognitive_flow_canonical_preserved":
                    (
                        self.mind.canonical
                        ==
                        canonical_after_o345
                    ),

                "interlayer_verified":
                    (
                        interlayer_result.status
                        ==
                        "ok"
                        and
                        interlayer_result.data[
                            "invariant_ok"
                        ]
                    ),

                "interlayer_same_snapshot":
                    interlayer_result.data[
                        "same_snapshot_for_all"
                    ]
                    is True,

                "interlayer_results_separate":
                    interlayer_result.data[
                        "results_stored_separately"
                    ]
                    is True,

                "interlayer_no_winner":
                    interlayer_result.data[
                        "winner"
                    ]
                    is None,

                "interlayer_no_execution":
                    interlayer_result.data[
                        "affects_execution"
                    ]
                    is False,

                "interlayer_no_main_answer_change":
                    interlayer_result.data[
                        "affects_main_answer"
                    ]
                    is False,

                "joint_choice_verified":
                    (
                        joint_choice_result.status
                        ==
                        "ok"
                        and
                        joint_choice_result.data[
                            "invariant_ok"
                        ]
                    ),

                "joint_choice_main_preserved":
                    joint_choice_result.data[
                        "deliberation"
                    ][
                        "main_preserved"
                    ]
                    is True,

                "joint_choice_possible_preserved":
                    joint_choice_result.data[
                        "deliberation"
                    ][
                        "possible_preserved"
                    ]
                    is True,

                "joint_choice_no_voting":
                    (
                        joint_choice_result.data[
                            "deliberation"
                        ][
                            "majority_vote_used"
                        ]
                        is False
                        and
                        joint_choice_result.data[
                            "deliberation"
                        ][
                            "vote_count_used"
                        ]
                        is False
                    ),

                "joint_choice_no_winner":
                    joint_choice_result.data[
                        "deliberation"
                    ][
                        "winner"
                    ]
                    is None,

                "joint_choice_no_execution":
                    joint_choice_result.data[
                        "deliberation"
                    ][
                        "execution_authorized"
                    ]
                    is False,

                "joint_choice_no_transaction":
                    joint_choice_result.data[
                        "deliberation"
                    ][
                        "transaction_authorized"
                    ]
                    is False,

                "v1_reflection_contract":
                    all(
                        key in reflection_result
                        for key in (
                            "as_before",
                            "as_now",
                            "joint_choice",
                        )
                    ),

                "v2_reflection_contract":
                    all(
                        key in reflection_result
                        for key in (
                            "voice_a",
                            "voice_b",
                            "debate",
                            "human_layer",
                            "execution_gate",
                            "compatibility",
                        )
                    ),
            },
        }


def run_thinking_cycle(
    data: Iterable[int],
    old_result: Any,
    unresolved: Any = None,
    root: str | Path | None = None,
    mind: MindState | None = None,
    o345_n: int | None = None,
    historical_history: Any = None,
    historical_candidate: Any = None,
    historical_pool_size: int = 49,
    topology_normal: Any = None,
    topology_observed: Any = None,
    hive_target: Any = None,
    hive_signal: Any = None,
    cortex_prime_signals: Any = None,
    cortex_prime_vector: Any = None,
    observer_field_enabled: bool = True,
    observer_field_count: int = 100,
    observer_field_external_salience: Any = None,
) -> dict[str, Any]:
    """
    Convenience entry point for one integrated thinking cycle.
    """

    cycle = MalyshThinkingCycle(
        root=root,
        mind=mind,
    )

    result = cycle.run(
        data=data,
        old_result=old_result,
        unresolved=unresolved,
        o345_n=o345_n,
        historical_history=historical_history,
        historical_candidate=historical_candidate,
        historical_pool_size=historical_pool_size,
        topology_normal=topology_normal,
        topology_observed=topology_observed,
        hive_target=hive_target,
        hive_signal=hive_signal,
        cortex_prime_signals=cortex_prime_signals,
        cortex_prime_vector=cortex_prime_vector,
        observer_field_enabled=observer_field_enabled,
        observer_field_count=observer_field_count,
        observer_field_external_salience=(
            observer_field_external_salience
        ),
    )

    if not all(
        result["invariants"].values()
    ):
        failed = [
            name
            for name, passed
            in result["invariants"].items()
            if not passed
        ]

        raise RuntimeError(
            "thinking-cycle invariants failed: "
            + ", ".join(failed)
        )

    # ACOUSTIC_ALPHABET_INTEGRATION_V1
    try:
        from malysh_system.acoustic_alphabet_integration import (
            attach_acoustic_alphabet,
        )
        result = attach_acoustic_alphabet(
            result,
            data=data,
            old_result=old_result,
            unresolved=unresolved,
        )
    except Exception as acoustic_alphabet_error:
        if isinstance(result, dict):
            diagnostics = result.setdefault(
                'diagnostics',
                {},
            )
            if isinstance(diagnostics, dict):
                diagnostics[
                    'acoustic_alphabet_error'
                ] = {
                    'type': type(
                        acoustic_alphabet_error
                    ).__name__,
                    'message': str(
                        acoustic_alphabet_error
                    ),
                    'decision_authority': False,
                }
    return result
