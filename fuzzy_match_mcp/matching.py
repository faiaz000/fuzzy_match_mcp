import re
import unicodedata
from typing import Any, Literal

from rapidfuzz import fuzz


MatchingProfile = Literal[
    "general",
    "company",
    "product",
    "address",
]

MatchingStrategy = Literal[
    "ratio",
    "partial",
    "token_sort",
    "token_set",
    "weighted",
    "strict",
]


SUPPORTED_PROFILES = {
    "general",
    "company",
    "product",
    "address",
}

SUPPORTED_STRATEGIES = {
    "ratio",
    "partial",
    "token_sort",
    "token_set",
    "weighted",
    "strict",
}


COMPANY_SUFFIXES = {
    "ag",
    "gmbh",
    "ug",
    "kg",
    "ohg",
    "gbr",
    "ltd",
    "limited",
    "inc",
    "incorporated",
    "llc",
    "corp",
    "corporation",
    "company",
    "aktiengesellschaft",
}


ADDRESS_ALIASES = {
    "street": "st",
    "strasse": "str",
    "straße": "str",
    "road": "rd",
    "avenue": "ave",
    "boulevard": "blvd",
    "apartment": "apt",
    "suite": "ste",
    "building": "bldg",
}


PRODUCT_UNIT_ALIASES = {
    "gigabyte": "gb",
    "gigabytes": "gb",
    "terabyte": "tb",
    "terabytes": "tb",
    "megabyte": "mb",
    "megabytes": "mb",
    "kilogram": "kg",
    "kilograms": "kg",
    "grams": "g",
    "inch": "in",
    "inches": "in",
}


def normalize_value(
    value: str,
    profile: MatchingProfile = "general",
) -> str:
    """
    Normalize text according to a selected matching profile.
    """
    # casefold handles international casing better than lower().
    # For example: Straße -> strasse
    normalized = value.casefold()

    # Separate letters from accent marks.
    normalized = unicodedata.normalize("NFKD", normalized)

    # Remove accent marks.
    normalized = "".join(
        character
        for character in normalized
        if not unicodedata.combining(character)
    )

    # Preserve the meaning of "&".
    normalized = normalized.replace("&", " and ")

    # Keep decimal points temporarily, for values such as 6.5 inches.
    normalized = re.sub(
        r"[^a-z0-9.\s]",
        " ",
        normalized,
    )

    # Remove periods unless they occur between two numbers.
    normalized = re.sub(
        r"(?<!\d)\.|\.(?!\d)",
        " ",
        normalized,
    )

    normalized = re.sub(r"\s+", " ", normalized).strip()

    if profile == "company":
        normalized = _normalize_company(normalized)

    elif profile == "product":
        normalized = _normalize_product(normalized)

    elif profile == "address":
        normalized = _normalize_address(normalized)

    return re.sub(r"\s+", " ", normalized).strip()


def _normalize_company(value: str) -> str:
    """Remove common legal suffixes from company names."""
    tokens = value.split()

    filtered_tokens = [
        token
        for token in tokens
        if token not in COMPANY_SUFFIXES
    ]

    # Standardize German/English conjunctions.
    filtered_tokens = [
        "and" if token == "und" else token
        for token in filtered_tokens
    ]

    return " ".join(filtered_tokens)


def _normalize_product(value: str) -> str:
    """Normalize common product names and measurement units."""
    normalized = value

    for original, replacement in PRODUCT_UNIT_ALIASES.items():
        normalized = re.sub(
            rf"\b{re.escape(original)}\b",
            replacement,
            normalized,
        )

    # 128 GB -> 128gb
    # 6.5 inch -> 6.5in
    normalized = re.sub(
        r"\b(\d+(?:\.\d+)?)\s*"
        r"(gb|tb|mb|kg|g|in)\b",
        r"\1\2",
        normalized,
    )

    # S 24 -> s24
    # X 100 -> x100
    normalized = re.sub(
        r"\b([a-z])\s+(\d{1,4})\b",
        r"\1\2",
        normalized,
    )

    return normalized


def _normalize_address(value: str) -> str:
    """Standardize common address terms."""
    tokens = value.split()

    normalized_tokens = [
        ADDRESS_ALIASES.get(token, token)
        for token in tokens
    ]

    return " ".join(normalized_tokens)


def calculate_scores_from_normalized(
    first: str,
    second: str,
) -> dict[str, float]:
    """Calculate fuzzy scores for already-normalized strings."""
    return {
        "ratio": round(fuzz.ratio(first, second), 2),
        "partial_ratio": round(
            fuzz.partial_ratio(first, second),
            2,
        ),
        "token_sort_ratio": round(
            fuzz.token_sort_ratio(first, second),
            2,
        ),
        "token_set_ratio": round(
            fuzz.token_set_ratio(first, second),
            2,
        ),
        "weighted_ratio": round(
            fuzz.WRatio(first, second),
            2,
        ),
    }


def calculate_similarity_scores(
    first: str,
    second: str,
    profile: MatchingProfile = "general",
) -> dict[str, float]:
    """Normalize and compare two strings."""
    normalized_first = normalize_value(first, profile)
    normalized_second = normalize_value(second, profile)

    return calculate_scores_from_normalized(
        normalized_first,
        normalized_second,
    )


def select_score(
    scores: dict[str, float],
    strategy: MatchingStrategy = "weighted",
) -> float:
    """Select or calculate the score used for the final decision."""
    if strategy == "ratio":
        return scores["ratio"]

    if strategy == "partial":
        return scores["partial_ratio"]

    if strategy == "token_sort":
        return scores["token_sort_ratio"]

    if strategy == "token_set":
        return scores["token_set_ratio"]

    if strategy == "weighted":
        return scores["weighted_ratio"]

    # Strict composite deliberately excludes partial_ratio.
    # partial_ratio can produce misleading scores when one short
    # string is contained inside a much longer string.
    strict_score = (
        scores["ratio"] * 0.40
        + scores["token_sort_ratio"] * 0.25
        + scores["token_set_ratio"] * 0.20
        + scores["weighted_ratio"] * 0.15
    )

    return round(strict_score, 2)


def compare_values(
    first: str,
    second: str,
    threshold: float,
    profile: MatchingProfile = "general",
    strategy: MatchingStrategy = "weighted",
) -> dict[str, Any]:
    """Compare two strings and return detailed results."""
    normalized_first = normalize_value(first, profile)
    normalized_second = normalize_value(second, profile)

    scores = calculate_scores_from_normalized(
        normalized_first,
        normalized_second,
    )

    selected_score = select_score(scores, strategy)

    return {
        "first": first,
        "second": second,
        "normalized_first": normalized_first,
        "normalized_second": normalized_second,
        "profile": profile,
        "strategy": strategy,
        "scores": scores,
        "selected_score": selected_score,
        "threshold": threshold,
        "is_match": selected_score >= threshold,
    }


def rank_values(
    query: str,
    choices: list[str],
    limit: int,
    threshold: float,
    profile: MatchingProfile = "general",
    strategy: MatchingStrategy = "weighted",
) -> list[dict[str, Any]]:
    """Rank candidate values by their similarity to a query."""
    normalized_query = normalize_value(query, profile)
    matches: list[dict[str, Any]] = []

    for index, choice in enumerate(choices):
        normalized_choice = normalize_value(choice, profile)

        scores = calculate_scores_from_normalized(
            normalized_query,
            normalized_choice,
        )

        selected_score = select_score(scores, strategy)

        if selected_score < threshold:
            continue

        matches.append(
            {
                "value": choice,
                "normalized_value": normalized_choice,
                "score": selected_score,
                "index": index,
            }
        )

    matches.sort(
        key=lambda match: (
            -match["score"],
            match["index"],
        )
    )

    return matches[:limit]


def explain_values(
    first: str,
    second: str,
    threshold: float,
    profile: MatchingProfile = "general",
    strategy: MatchingStrategy = "strict",
) -> dict[str, Any]:
    """Compare two strings and explain the result deterministically."""
    comparison = compare_values(
        first=first,
        second=second,
        threshold=threshold,
        profile=profile,
        strategy=strategy,
    )

    first_tokens = set(
        comparison["normalized_first"].split()
    )
    second_tokens = set(
        comparison["normalized_second"].split()
    )

    common_tokens = sorted(first_tokens & second_tokens)
    only_in_first = sorted(first_tokens - second_tokens)
    only_in_second = sorted(second_tokens - first_tokens)

    all_tokens = first_tokens | second_tokens

    token_overlap = (
        len(common_tokens) / len(all_tokens) * 100
        if all_tokens
        else 100.0
    )

    if (
        comparison["normalized_first"]
        == comparison["normalized_second"]
    ):
        explanation = (
            "The strings are identical after normalization."
        )
    elif comparison["is_match"] and token_overlap >= 70:
        explanation = (
            "The strings share most of their meaningful tokens "
            "and exceed the selected similarity threshold."
        )
    elif comparison["is_match"]:
        explanation = (
            "The selected fuzzy-matching strategy considers the "
            "strings sufficiently similar."
        )
    elif token_overlap >= 70:
        explanation = (
            "The strings share many tokens, but their similarity "
            "score does not reach the selected threshold."
        )
    else:
        explanation = (
            "The strings have insufficient token overlap and do "
            "not reach the selected similarity threshold."
        )

    return {
        **comparison,
        "common_tokens": common_tokens,
        "only_in_first": only_in_first,
        "only_in_second": only_in_second,
        "token_overlap_percent": round(token_overlap, 2),
        "explanation": explanation,
    }