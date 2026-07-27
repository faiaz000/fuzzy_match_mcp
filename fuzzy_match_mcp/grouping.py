from typing import Any

from .matching import (
    MatchingProfile,
    MatchingStrategy,
    calculate_scores_from_normalized,
    normalize_value,
    select_score,
)


def find_duplicate_groups(
    values: list[str],
    threshold: float,
    profile: MatchingProfile = "general",
    strategy: MatchingStrategy = "strict",
) -> dict[str, Any]:
    """
    Group similar strings using pairwise comparison and union-find.

    Note:
    If A matches B and B matches C, all three values may be placed
    in the same group even if A does not directly match C.
    """
    normalized_values = [
        normalize_value(value, profile)
        for value in values
    ]

    parents = list(range(len(values)))

    def find(index: int) -> int:
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]

        return index

    def union(first_index: int, second_index: int) -> None:
        first_root = find(first_index)
        second_root = find(second_index)

        if first_root != second_root:
            parents[second_root] = first_root

    comparisons = 0

    for first_index in range(len(values)):
        for second_index in range(
            first_index + 1,
            len(values),
        ):
            comparisons += 1

            scores = calculate_scores_from_normalized(
                normalized_values[first_index],
                normalized_values[second_index],
            )

            score = select_score(scores, strategy)

            if score >= threshold:
                union(first_index, second_index)

    grouped_indices: dict[int, list[int]] = {}

    for index in range(len(values)):
        root = find(index)
        grouped_indices.setdefault(root, []).append(index)

    duplicate_groups: list[dict[str, Any]] = []

    for indices in grouped_indices.values():
        if len(indices) < 2:
            continue

        canonical_index = _choose_canonical(
            indices=indices,
            values=values,
            normalized_values=normalized_values,
        )

        members: list[dict[str, Any]] = []

        for index in indices:
            scores = calculate_scores_from_normalized(
                normalized_values[canonical_index],
                normalized_values[index],
            )

            score = select_score(scores, strategy)

            members.append(
                {
                    "value": values[index],
                    "normalized_value": normalized_values[index],
                    "score_to_canonical": score,
                    "index": index,
                }
            )

        members.sort(
            key=lambda member: (
                -member["score_to_canonical"],
                member["index"],
            )
        )

        duplicate_groups.append(
            {
                "canonical": values[canonical_index],
                "canonical_index": canonical_index,
                "count": len(indices),
                "members": members,
            }
        )

    duplicate_groups.sort(
        key=lambda group: (
            -group["count"],
            group["canonical_index"],
        )
    )

    grouped_value_indices = {
        member["index"]
        for group in duplicate_groups
        for member in group["members"]
    }

    unmatched_values = [
        {
            "value": value,
            "index": index,
        }
        for index, value in enumerate(values)
        if index not in grouped_value_indices
    ]

    return {
        "profile": profile,
        "strategy": strategy,
        "threshold": threshold,
        "input_count": len(values),
        "comparisons": comparisons,
        "duplicate_group_count": len(duplicate_groups),
        "duplicate_groups": duplicate_groups,
        "unmatched_values": unmatched_values,
    }


def _choose_canonical(
    indices: list[int],
    values: list[str],
    normalized_values: list[str],
) -> int:
    """
    Choose the most informative value as the canonical value.

    Preference:
    1. More unique normalized tokens
    2. Longer original string
    3. Earlier input position
    """
    return max(
        indices,
        key=lambda index: (
            len(set(normalized_values[index].split())),
            len(values[index]),
            -index,
        ),
    )