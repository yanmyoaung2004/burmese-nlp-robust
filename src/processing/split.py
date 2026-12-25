"""Group-based dataset splitting to prevent semantic-scenario leakage."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Iterable

SPLIT_NAMES = ("train", "validation", "test")


def _get(record: Any, field_name: str) -> Any:
    if isinstance(record, dict):
        return record.get(field_name)
    return getattr(record, field_name)


def _split_groups(
    groups: list[str],
    *,
    train_ratio: float,
    validation_ratio: float,
    test_ratio: float,
    seed: int,
) -> dict[str, set[str]]:
    """Split a list of unique group IDs into train/validation/test."""
    n_groups = len(groups)
    if n_groups < 3:
        raise ValueError("need at least 3 distinct semantic groups to create 3 splits")

    import numpy as np
    from sklearn.model_selection import GroupShuffleSplit

    groups_arr = np.array(groups, dtype=object)
    n_test = max(1, int(round(n_groups * test_ratio)))
    n_val = max(1, int(round(n_groups * validation_ratio)))
    if n_test + n_val >= n_groups:
        n_val, n_test = 1, 1
    n_holdout = n_val + n_test

    first_splitter = GroupShuffleSplit(
        n_splits=1, test_size=n_holdout / n_groups, random_state=seed
    )
    train_idx, holdout_idx = next(
        first_splitter.split(groups_arr, groups=groups_arr)
    )
    train_groups = set(groups_arr[train_idx])
    holdout_groups_arr = groups_arr[holdout_idx]

    second_splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=n_test / len(holdout_groups_arr),
        random_state=seed + 1,
    )
    val_idx, test_idx = next(
        second_splitter.split(holdout_groups_arr, groups=holdout_groups_arr)
    )
    return {
        "train": train_groups,
        "validation": set(holdout_groups_arr[val_idx]),
        "test": set(holdout_groups_arr[test_idx]),
    }


def assign_group_splits(
    records: Iterable[Any],
    *,
    train_ratio: float = 0.70,
    validation_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42,
    group_field: str = "semantic_group_id",
    stratify_field: str | None = None,
) -> dict[str, list[Any]]:
    """Split records into train/validation/test by ``group_field``.

    All variants sharing a semantic group stay in the same split. Uses scikit-learn's
    ``GroupShuffleSplit`` on the list of unique groups so ratios apply to groups.
    When ``stratify_field`` is provided (e.g. ``intent``), groups are split within each
    stratum so every split contains representatives of each stratum when feasible.
    """
    if not math.isclose(
        train_ratio + validation_ratio + test_ratio, 1.0, abs_tol=1e-6
    ):
        raise ValueError("train_ratio + validation_ratio + test_ratio must equal 1.0")
    if min(train_ratio, validation_ratio, test_ratio) <= 0:
        raise ValueError("all split ratios must be positive")

    items = list(records)
    if not items:
        raise ValueError("cannot split an empty record list")

    group_to_stratum: dict[str, str] = {}
    group_to_split: dict[str, str] = {}
    groups_in_order: list[str] = []
    for record in items:
        group = _get(record, group_field)
        if group is None or not str(group).strip():
            raise ValueError(f"missing or empty {group_field!r} on a record")
        group_str = str(group)
        if group_str not in group_to_stratum:
            groups_in_order.append(group_str)
            stratum = _get(record, stratify_field) if stratify_field else "__all__"
            group_to_stratum[group_str] = str(stratum)

    if stratify_field is None:
        split_groups = _split_groups(
            groups_in_order,
            train_ratio=train_ratio,
            validation_ratio=validation_ratio,
            test_ratio=test_ratio,
            seed=seed,
        )
        for name, group_set in split_groups.items():
            for group in group_set:
                group_to_split[group] = name
    else:
        strata: dict[str, list[str]] = {}
        for group in groups_in_order:
            strata.setdefault(group_to_stratum[group], []).append(group)
        for offset, stratum in enumerate(sorted(strata)):
            stratum_groups = strata[stratum]
            if len(stratum_groups) < 3:
                # Keep tiny strata in train rather than making leakage-prone guesses.
                for group in stratum_groups:
                    group_to_split[group] = "train"
                continue
            split_groups = _split_groups(
                stratum_groups,
                train_ratio=train_ratio,
                validation_ratio=validation_ratio,
                test_ratio=test_ratio,
                seed=seed + offset,
            )
            for name, group_set in split_groups.items():
                for group in group_set:
                    group_to_split[group] = name

    splits: dict[str, list[Any]] = {name: [] for name in SPLIT_NAMES}
    for record in items:
        splits[group_to_split[str(_get(record, group_field))]].append(record)

    if not verify_no_group_leakage(splits, group_field=group_field):
        raise RuntimeError("group leakage detected after splitting")
    return splits


def verify_no_group_leakage(
    splits: dict[str, list[Any]],
    group_field: str = "semantic_group_id",
) -> bool:
    """Return True iff no semantic group appears in more than one split."""
    group_sets: dict[str, set[str]] = {}
    for name, records in splits.items():
        group_sets[name] = {str(_get(record, group_field)) for record in records}
    names = list(group_sets)
    for i, name_a in enumerate(names):
        for name_b in names[i + 1 :]:
            if group_sets[name_a] & group_sets[name_b]:
                return False
    return True


def split_summary(
    splits: dict[str, list[Any]],
    variation_field: str = "variation",
) -> dict[str, Any]:
    """Return counts per split and per variation for reporting."""
    summary: dict[str, Any] = {}
    for name, records in splits.items():
        variations = Counter(str(_get(r, variation_field)) for r in records)
        summary[name] = {
            "count": len(records),
            "variations": dict(sorted(variations.items())),
        }
    return summary
