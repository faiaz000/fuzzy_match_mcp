from fuzzy_match_mcp.grouping import (
    find_duplicate_groups,
)
from fuzzy_match_mcp.matching import (
    compare_values,
    explain_values,
    normalize_value,
    rank_values,
)


def test_general_normalization() -> None:
    result = normalize_value(
        "  Müller & Söhne!  "
    )

    assert result == "muller and sohne"


def test_german_sharp_s() -> None:
    result = normalize_value(
        "Straße"
    )

    assert result == "strasse"


def test_company_profile() -> None:
    result = normalize_value(
        "Deutsche Bank Aktiengesellschaft",
        profile="company",
    )

    assert result == "deutsche bank"


def test_product_profile() -> None:
    result = normalize_value(
        "Samsung Galaxy S 24 128 GB",
        profile="product",
    )

    assert result == "samsung galaxy s24 128gb"


def test_address_profile() -> None:
    result = normalize_value(
        "12 Example Street Apartment 5",
        profile="address",
    )

    assert result == "12 example st apt 5"


def test_identical_values_match() -> None:
    result = compare_values(
        first="Deutsche-Bank AG",
        second="Deutsche Bank AG",
        threshold=80,
        profile="general",
        strategy="strict",
    )

    assert result["is_match"] is True
    assert result["selected_score"] == 100


def test_company_profile_matches_suffix_variants() -> None:
    result = compare_values(
        first="Deutsche Bank AG",
        second="Deutsche Bank Aktiengesellschaft",
        threshold=90,
        profile="company",
        strategy="strict",
    )

    assert result["is_match"] is True


def test_different_values_do_not_match() -> None:
    result = compare_values(
        first="Deutsche Bank",
        second="Apple iPhone",
        threshold=80,
        strategy="strict",
    )

    assert result["is_match"] is False


def test_partial_strategy_can_be_more_permissive() -> None:
    result = compare_values(
        first="Apple",
        second="Apple iPhone 15 Pro Max",
        threshold=90,
        strategy="partial",
    )

    assert result["selected_score"] == 100


def test_rank_values() -> None:
    matches = rank_values(
        query="Samsung Galaxy S24",
        choices=[
            "Apple iPhone 15",
            "Samsung Galaxy S24 128GB",
            "Google Pixel 9",
        ],
        limit=2,
        threshold=0,
        profile="product",
        strategy="weighted",
    )

    assert len(matches) == 2
    assert (
        matches[0]["value"]
        == "Samsung Galaxy S24 128GB"
    )


def test_explain_match() -> None:
    result = explain_values(
        first="Samsung Galaxy S24 128GB Black",
        second="Galaxy S24 Black 128 GB",
        threshold=75,
        profile="product",
        strategy="strict",
    )

    assert "galaxy" in result["common_tokens"]
    assert "s24" in result["common_tokens"]
    assert "explanation" in result


def test_duplicate_groups() -> None:
    result = find_duplicate_groups(
        values=[
            "Deutsche Bank AG",
            "Deutsche-Bank Aktiengesellschaft",
            "Commerzbank AG",
            "Commerz Bank",
            "Amazon GmbH",
        ],
        threshold=80,
        profile="company",
        strategy="strict",
    )

    assert result["duplicate_group_count"] >= 1