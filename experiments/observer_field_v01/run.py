#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json

from malysh_system.observer_field import (
    ObserverField,
    deterministic_configs,
)


def run_experiment() -> dict:
    state = [
        0.15,
        0.75,
        0.30,
        0.55,
        0.20,
    ]

    external_salience = [
        0.0,
        1.0,
        0.0,
        0.0,
        0.0,
    ]

    configs = deterministic_configs(
        count=1000,
        dimension=len(state),
    )

    field = ObserverField(
        seed=345,
        bandwidth=0.08,
    )

    independent = field.run_independent(
        state,
        configs,
        external_salience=external_salience,
    )

    connected = field.run_connected(
        state,
        configs,
        independent,
        external_salience=external_salience,
    )

    result = field.analyse(
        independent,
        connected,
    )

    result["experiment"] = {
        "name": "observer_field_v01",
        "observer_count": len(configs),
        "state": state,
        "external_salience": external_salience,
        "seed": 345,
        "bandwidth": 0.08,
    }

    return result


def main() -> None:
    result = run_experiment()

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
