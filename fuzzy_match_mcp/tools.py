from typing import Any

from mcp.server.fastmcp import FastMCP

from .grouping import (
    find_duplicate_groups as group_duplicate_values,
)
from .matching import (
    MatchingProfile,
    MatchingStrategy,
    compare_values,
    explain_values,
    normalize_value,
    rank_values,
)
from .validators import (
    validate_choices,
    validate_group_values,
    validate_limit,
    validate_profile,
    validate_strategy,
    validate_text,
    validate_threshold,
)


def register_tools(mcp: FastMCP) -> None:
    """Register all fuzzy matching MCP tools."""

    @mcp.tool()
    def normalize_text(
        value: str,
        profile: MatchingProfile = "general",
    ) -> dict[str, str]:
        """
        Normalize text before fuzzy matching.

        Profiles:
        - general: standard text normalization
        - company: removes legal company suffixes
        - product: standardizes product units and model names
        - address: standardizes common address terms

        Args:
            value: Text to normalize.
            profile: Type of normalization to apply.
        """
        validate_text(value, "value")
        validate_profile(profile)

        return {
            "original": value,
            "profile": profile,
            "normalized": normalize_value(
                value,
                profile,
            ),
        }

    @mcp.tool()
    def compare_strings(
        first: str,
        second: str,
        threshold: float = 80,
        profile: MatchingProfile = "general",
        strategy: MatchingStrategy = "weighted",
    ) -> dict[str, Any]:
        """
        Compare two strings using fuzzy matching.

        Strategies:
        - ratio
        - partial
        - token_sort
        - token_set
        - weighted
        - strict

        Args:
            first: First text value.
            second: Second text value.
            threshold: Minimum score required for a match.
            profile: Normalization profile.
            strategy: Score-selection strategy.
        """
        validate_text(first, "first")
        validate_text(second, "second")
        validate_threshold(threshold)
        validate_profile(profile)
        validate_strategy(strategy)

        return compare_values(
            first=first,
            second=second,
            threshold=threshold,
            profile=profile,
            strategy=strategy,
        )

    @mcp.tool()
    def find_best_matches(
        query: str,
        choices: list[str],
        limit: int = 5,
        threshold: float = 0,
        profile: MatchingProfile = "general",
        strategy: MatchingStrategy = "weighted",
    ) -> dict[str, Any]:
        """
        Find and rank candidate strings most similar to a query.

        Args:
            query: Text to search for.
            choices: Candidate values.
            limit: Maximum number of matches.
            threshold: Minimum similarity score.
            profile: Normalization profile.
            strategy: Score-selection strategy.
        """
        validate_text(query, "query")
        validate_choices(choices)
        validate_limit(limit)
        validate_threshold(threshold)
        validate_profile(profile)
        validate_strategy(strategy)

        matches = rank_values(
            query=query,
            choices=choices,
            limit=limit,
            threshold=threshold,
            profile=profile,
            strategy=strategy,
        )

        return {
            "query": query,
            "normalized_query": normalize_value(
                query,
                profile,
            ),
            "profile": profile,
            "strategy": strategy,
            "threshold": threshold,
            "total_candidates": len(choices),
            "returned_matches": len(matches),
            "matches": matches,
        }

    @mcp.tool()
    def find_duplicate_groups(
        values: list[str],
        threshold: float = 85,
        profile: MatchingProfile = "general",
        strategy: MatchingStrategy = "strict",
    ) -> dict[str, Any]:
        """
        Group strings that probably represent the same entity.

        Useful for:
        - company-name deduplication
        - customer-name cleanup
        - product catalogue cleanup
        - contact-list cleanup

        Args:
            values: Values to examine.
            threshold: Minimum score for joining a group.
            profile: Normalization profile.
            strategy: Score-selection strategy.
        """
        validate_group_values(values)
        validate_threshold(threshold)
        validate_profile(profile)
        validate_strategy(strategy)

        return group_duplicate_values(
            values=values,
            threshold=threshold,
            profile=profile,
            strategy=strategy,
        )

    @mcp.tool()
    def explain_match(
        first: str,
        second: str,
        threshold: float = 80,
        profile: MatchingProfile = "general",
        strategy: MatchingStrategy = "strict",
    ) -> dict[str, Any]:
        """
        Compare two strings and explain why they match or differ.

        Args:
            first: First text value.
            second: Second text value.
            threshold: Minimum score required for a match.
            profile: Normalization profile.
            strategy: Score-selection strategy.
        """
        validate_text(first, "first")
        validate_text(second, "second")
        validate_threshold(threshold)
        validate_profile(profile)
        validate_strategy(strategy)

        return explain_values(
            first=first,
            second=second,
            threshold=threshold,
            profile=profile,
            strategy=strategy,
        )