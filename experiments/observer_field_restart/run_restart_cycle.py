#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import sys
from copy import deepcopy
from pathlib import Path

from malysh_system.mind_persistence import (
    MindPersistence,
)

from malysh_system.thinking_cycle import (
    MalyshThinkingCycle,
)


SCHEMA = "malysh.full-principle.restart.v1"


def l1(left, right):
    if len(left) != len(right):
        raise ValueError(
            "vector dimension mismatch"
        )

    return sum(
        abs(a - b)
        for a, b in zip(left, right)
    )


def experience_from_snapshot(snapshot):
    experience = snapshot[
        "experience"
    ][
        "ObserverFieldReobservation"
    ]

    assert experience["revisable"] is True

    assert (
        experience["canonical_claim"]
        is False
    )

    return deepcopy(experience)


def run_cycle(
    mind,
    *,
    data,
    salience,
    unresolved_name,
):
    cycle = MalyshThinkingCycle(
        mind=mind
    )

    return cycle.run(
        data=data,

        old_result={},

        unresolved={
            "name":
                unresolved_name,

            "status":
                "named_unresolved",
        },

        observer_field_enabled=True,

        observer_field_count=64,

        observer_field_external_salience=
            salience,
    )


def main():
    if len(sys.argv) != 3:
        raise SystemExit(
            "usage: run_restart_cycle.py "
            "STORAGE_DIR RESULT_JSON"
        )

    storage = Path(sys.argv[1])
    output = Path(sys.argv[2])

    storage.mkdir(
        parents=True,
        exist_ok=True,
    )

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    first_cycle = MalyshThinkingCycle()

    result_1 = first_cycle.run(
        data=[
            1,
            2,
            3,
            4,
            5,
        ],

        old_result={},

        unresolved={
            "name":
                "restart_cycle_one",

            "status":
                "named_unresolved",
        },

        observer_field_enabled=True,

        observer_field_count=64,

        observer_field_external_salience=[
            0.0,
            1.0,
            0.0,
            0.0,
            0.0,
        ],
    )

    mind_1 = first_cycle.mind
    snapshot_1 = mind_1.snapshot()

    experience_1 = (
        experience_from_snapshot(
            snapshot_1
        )
    )

    comparison_1 = deepcopy(
        experience_1["comparison"]
    )

    persistence = MindPersistence(
        storage
    )

    commit_1 = persistence.persist(
        mind_1,
        source=(
            "observer-field-"
            "full-principle-cycle-1"
        ),
    )

    assert commit_1["invariant_ok"] is True

    recovered_mind, recovery_metadata = (
        persistence.recover()
    )

    recovered_snapshot = (
        recovered_mind.snapshot()
    )

    assert (
        recovery_metadata["invariant_ok"]
        is True
    )

    assert (
        recovery_metadata["snapshot_equal"]
        is True
    )

    assert recovered_snapshot == snapshot_1

    assert recovered_mind is not mind_1

    recovered_experience = (
        experience_from_snapshot(
            recovered_snapshot
        )
    )

    assert (
        recovered_experience
        ==
        experience_1
    )

    result_2 = run_cycle(
        recovered_mind,

        data=[
            1,
            2,
            3,
            4,
            6,
        ],

        salience=[
            1.0,
            0.0,
            0.0,
            0.0,
            0.0,
        ],

        unresolved_name=
            "restart_cycle_two",
    )

    snapshot_2 = (
        recovered_mind.snapshot()
    )

    experience_2 = (
        experience_from_snapshot(
            snapshot_2
        )
    )

    comparison_2 = deepcopy(
        experience_2["comparison"]
    )

    previous_second_center = (
        comparison_1[
            "second_independent_centroid"
        ]
    )

    current_second_center = (
        comparison_2[
            "second_independent_centroid"
        ]
    )

    experience_change = l1(
        previous_second_center,
        current_second_center,
    )

    revision = {
        "schema":
            "malysh.observer-field."
            "experience-revision.v1",

        "source":
            "ObserverFieldReobservation",

        "previous_experience":
            experience_1,

        "current_experience":
            experience_2,

        "second_centroid_l1_change":
            experience_change,

        "previous_field_change":
            comparison_1[
                "independent_centroid_l1"
            ],

        "current_field_change":
            comparison_2[
                "independent_centroid_l1"
            ],

        "previous_minority_count":
            comparison_1[
                "second_minority_count"
            ],

        "current_minority_count":
            comparison_2[
                "second_minority_count"
            ],

        "hypothesis_revised":
            experience_change > 0.0,

        "canonical_claim":
            False,

        "revisable":
            True,

        "winner":
            None,

        "execution_authorized":
            False,
    }

    next_step = {
        "schema":
            "malysh.observer-field."
            "next-step-proposal.v1",

        "source":
            "ObserverFieldRevision",

        "kind":
            "safe_internal_proposal",

        "reason":
            (
                "recovered experience differs "
                "from the new observation"
                if experience_change > 0.0
                else
                "new observation confirmed "
                "the recovered experience"
            ),

        "requested_operation":
            (
                "compare_future_cycle"
            ),

        "previous_experience_preserved":
            True,

        "current_experience_preserved":
            True,

        "external_action":
            False,

        "canonical_write":
            False,

        "winner":
            None,
    }

    recovered_mind.remember(
        "ObserverFieldRevision",
        revision,
    )

    recovered_mind.reflect(
        "OBSERVER_FIELD_NEXT_STEP",
        next_step,
    )

    final_snapshot = (
        recovered_mind.snapshot()
    )

    assert (
        final_snapshot["experience"][
            "ObserverFieldRevision"
        ]["hypothesis_revised"]
        is True
    )

    assert (
        final_snapshot["experience"][
            "ObserverFieldRevision"
        ]["canonical_claim"]
        is False
    )

    assert (
        final_snapshot["reflections"][
            "OBSERVER_FIELD_NEXT_STEP"
        ]["external_action"]
        is False
    )

    assert (
        final_snapshot["reflections"][
            "OBSERVER_FIELD_NEXT_STEP"
        ]["canonical_write"]
        is False
    )

    commit_2 = persistence.persist(
        recovered_mind,
        source=(
            "observer-field-"
            "full-principle-cycle-2"
        ),
    )

    assert commit_2["invariant_ok"] is True

    recovered_final, final_metadata = (
        persistence.recover()
    )

    final_recovered_snapshot = (
        recovered_final.snapshot()
    )

    assert (
        final_metadata["invariant_ok"]
        is True
    )

    assert (
        final_metadata["snapshot_equal"]
        is True
    )

    assert (
        final_recovered_snapshot
        ==
        final_snapshot
    )

    storage_inventory = sorted(
        str(path.relative_to(storage))
        for path in storage.rglob("*")
        if path.is_file()
    )

    verified = {
        "cycle_1_completed":
            result_1[
                "observer_field_reobservation"
            ]["status"]
            ==
            "completed",

        "cycle_1_remembered":
            (
                "ObserverFieldReobservation"
                in snapshot_1["experience"]
            ),

        "persist_1_valid":
            commit_1["invariant_ok"]
            is True,

        "recovery_valid":
            recovery_metadata[
                "invariant_ok"
            ]
            is True,

        "snapshot_exact":
            recovered_snapshot
            ==
            snapshot_1,

        "experience_exact":
            recovered_experience
            ==
            experience_1,

        "cycle_2_completed":
            result_2[
                "observer_field_reobservation"
            ]["status"]
            ==
            "completed",

        "past_experience_available":
            recovered_experience
            ==
            experience_1,

        "new_experience_created":
            experience_2
            !=
            experience_1,

        "revision_created":
            revision[
                "hypothesis_revised"
            ]
            is True,

        "next_step_proposed":
            (
                "OBSERVER_FIELD_NEXT_STEP"
                in
                final_snapshot[
                    "reflections"
                ]
            ),

        "no_winner":
            revision["winner"]
            is None
            and
            next_step["winner"]
            is None,

        "no_execution":
            revision[
                "execution_authorized"
            ]
            is False
            and
            next_step[
                "external_action"
            ]
            is False,

        "no_canonical_claim":
            revision[
                "canonical_claim"
            ]
            is False
            and
            next_step[
                "canonical_write"
            ]
            is False,

        "persist_2_valid":
            commit_2["invariant_ok"]
            is True,

        "final_recovery_exact":
            final_recovered_snapshot
            ==
            final_snapshot,
    }

    assert all(
        verified.values()
    )

    artifact = {
        "schema": SCHEMA,

        "principle": [
            "think",
            "hypothesize",
            "observe",
            "test",
            "reobserve",
            "compare",
            "remember",
            "restart",
            "recover",
            "revise",
            "propose_next",
        ],

        "cycle_1": {
            "observer_field_status":
                result_1[
                    "observer_field"
                ]["status"],

            "reobservation_status":
                result_1[
                    "observer_field_reobservation"
                ]["status"],

            "experience":
                experience_1,
        },

        "persistence_1": {
            "commit":
                commit_1,

            "recovery_metadata":
                recovery_metadata,

            "snapshot_equal":
                recovered_snapshot
                ==
                snapshot_1,

            "experience_equal":
                recovered_experience
                ==
                experience_1,
        },

        "cycle_2": {
            "observer_field_status":
                result_2[
                    "observer_field"
                ]["status"],

            "reobservation_status":
                result_2[
                    "observer_field_reobservation"
                ]["status"],

            "experience":
                experience_2,
        },

        "revision":
            revision,

        "next_step":
            next_step,

        "persistence_2": {
            "commit":
                commit_2,

            "recovery_metadata":
                final_metadata,

            "snapshot_equal":
                final_recovered_snapshot
                ==
                final_snapshot,
        },

        "storage_inventory":
            storage_inventory,

        "verified":
            verified,
    }

    output.write_text(
        json.dumps(
            artifact,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("[PASS] Cycle 1 completed")
    print("[PASS] Experience created")
    print("[PASS] Snapshot persisted")
    print("[PASS] WAL/checkpoint storage created")
    print("[PASS] Fresh MindState recovered")
    print("[PASS] Snapshot equality")
    print("[PASS] Experience equality")
    print("[PASS] Cycle 2 completed")
    print("[PASS] Recovered experience available")
    print("[PASS] New experience created")
    print("[PASS] Hypothesis revised")
    print("[PASS] Next step proposed")
    print("[PASS] Final state persisted")
    print("[PASS] Final recovery exact")
    print("[PASS] No winner")
    print("[PASS] No execution")
    print("[PASS] No canonical claim")

    print(
        "[PASS] Experience L1 change:",
        experience_change,
    )

    print(
        "[PASS] Minority count:",
        revision[
            "previous_minority_count"
        ],
        "->",
        revision[
            "current_minority_count"
        ],
    )

    print(
        "[PASS] Storage files:",
        storage_inventory,
    )


if __name__ == "__main__":
    main()
