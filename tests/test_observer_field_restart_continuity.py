#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import subprocess
import sys
from pathlib import Path


def test_full_principle_survives_restart(
    tmp_path,
):
    root = Path(__file__).resolve().parents[1]

    script = (
        root
        / "experiments"
        / "observer_field_restart"
        / "run_restart_cycle.py"
    )

    storage = tmp_path / "storage"
    output = tmp_path / "result.json"

    completed = subprocess.run(
        [
            sys.executable,
            str(script),
            str(storage),
            str(output),
        ],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )

    assert completed.returncode == 0, (
        completed.stdout
        + "\n"
        + completed.stderr
    )

    assert output.is_file()

    artifact = json.loads(
        output.read_text(
            encoding="utf-8"
        )
    )

    assert all(
        artifact["verified"].values()
    )

    assert (
        artifact["persistence_1"][
            "snapshot_equal"
        ]
        is True
    )

    assert (
        artifact["persistence_1"][
            "experience_equal"
        ]
        is True
    )

    assert (
        artifact["revision"][
            "hypothesis_revised"
        ]
        is True
    )

    assert (
        artifact["next_step"][
            "external_action"
        ]
        is False
    )

    assert (
        artifact["persistence_2"][
            "snapshot_equal"
        ]
        is True
    )

    assert artifact["storage_inventory"]
