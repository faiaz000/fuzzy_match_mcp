from .matching import (
    SUPPORTED_PROFILES,
    SUPPORTED_STRATEGIES,
)


def validate_text(
    value: str,
    field_name: str,
) -> None:
    """Validate required text."""
    if not isinstance(value, str):
        raise TypeError(
            f"{field_name} must be a string"
        )

    if not value.strip():
        raise ValueError(
            f"{field_name} cannot be empty"
        )


def validate_threshold(threshold: float) -> None:
    """Validate a similarity threshold."""
    if isinstance(threshold, bool) or not isinstance(
        threshold,
        (int, float),
    ):
        raise TypeError(
            "threshold must be a number"
        )

    if not 0 <= threshold <= 100:
        raise ValueError(
            "threshold must be between 0 and 100"
        )


def validate_limit(limit: int) -> None:
    """Validate the maximum result count."""
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError(
            "limit must be an integer"
        )

    if not 1 <= limit <= 100:
        raise ValueError(
            "limit must be between 1 and 100"
        )


def validate_choices(
    choices: list[str],
) -> None:
    """Validate candidate strings used for ranking."""
    if not isinstance(choices, list):
        raise TypeError(
            "choices must be a list"
        )

    if len(choices) > 10_000:
        raise ValueError(
            "A maximum of 10,000 choices is supported"
        )

    invalid_indices = [
        index
        for index, choice in enumerate(choices)
        if not isinstance(choice, str)
        or not choice.strip()
    ]

    if invalid_indices:
        raise ValueError(
            "All choices must be non-empty strings. "
            f"Invalid indices: {invalid_indices}"
        )


def validate_group_values(
    values: list[str],
) -> None:
    """Validate values used for duplicate grouping."""
    if not isinstance(values, list):
        raise TypeError(
            "values must be a list"
        )

    if len(values) < 2:
        raise ValueError(
            "At least two values are required"
        )

    if len(values) > 500:
        raise ValueError(
            "A maximum of 500 values is supported for "
            "duplicate grouping"
        )

    invalid_indices = [
        index
        for index, value in enumerate(values)
        if not isinstance(value, str)
        or not value.strip()
    ]

    if invalid_indices:
        raise ValueError(
            "All values must be non-empty strings. "
            f"Invalid indices: {invalid_indices}"
        )


def validate_profile(profile: str) -> None:
    """Validate the matching profile."""
    if profile not in SUPPORTED_PROFILES:
        allowed = ", ".join(
            sorted(SUPPORTED_PROFILES)
        )

        raise ValueError(
            f"Unsupported profile '{profile}'. "
            f"Allowed profiles: {allowed}"
        )


def validate_strategy(strategy: str) -> None:
    """Validate the matching strategy."""
    if strategy not in SUPPORTED_STRATEGIES:
        allowed = ", ".join(
            sorted(SUPPORTED_STRATEGIES)
        )

        raise ValueError(
            f"Unsupported strategy '{strategy}'. "
            f"Allowed strategies: {allowed}"
        )