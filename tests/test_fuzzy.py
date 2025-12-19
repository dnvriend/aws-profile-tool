"""Tests for fuzzy subsequence matching."""

from aws_profile_tool.fuzzy import fuzzy_filter, fuzzy_match


class TestFuzzyMatch:
    """Tests for fuzzy_match function."""

    def test_empty_query_matches_everything(self) -> None:
        """Empty query should match any text."""
        result = fuzzy_match("", "any-text")
        assert result is not None
        assert result.text == "any-text"
        assert result.matched_indices == []

    def test_exact_match(self) -> None:
        """Exact match should work."""
        result = fuzzy_match("test", "test")
        assert result is not None
        assert result.text == "test"
        assert result.matched_indices == [0, 1, 2, 3]

    def test_substring_match(self) -> None:
        """Substring should match."""
        result = fuzzy_match("test", "my-test-profile")
        assert result is not None

    def test_subsequence_match_vztest(self) -> None:
        """vztest should match vzlz-kahunabe-cpe-test."""
        result = fuzzy_match("vztest", "vzlz-kahunabe-cpe-test")
        assert result is not None

    def test_subsequence_match_cpetest(self) -> None:
        """cpetest should match vzlz-kahunabe-cpe-test."""
        result = fuzzy_match("cpetest", "vzlz-kahunabe-cpe-test")
        assert result is not None

    def test_subsequence_match_eshpreprod(self) -> None:
        """eshpreprod should match eshop-preprod."""
        result = fuzzy_match("eshpreprod", "eshop-preprod")
        assert result is not None

    def test_no_match_wrong_order(self) -> None:
        """Characters in wrong order should not match."""
        result = fuzzy_match("tset", "test")
        assert result is None

    def test_no_match_missing_chars(self) -> None:
        """Missing characters should not match."""
        result = fuzzy_match("xyz", "abc")
        assert result is None

    def test_case_insensitive(self) -> None:
        """Matching should be case insensitive."""
        result = fuzzy_match("TEST", "test-profile")
        assert result is not None

    def test_query_longer_than_text(self) -> None:
        """Query longer than text should not match."""
        result = fuzzy_match("longer-query", "short")
        assert result is None

    def test_word_boundary_scoring(self) -> None:
        """Word boundary matches should score higher."""
        result1 = fuzzy_match("cp", "cpe-test")  # Match at boundary
        result2 = fuzzy_match("cp", "scope")  # Match in middle
        assert result1 is not None
        assert result2 is not None
        # Word boundary match should score higher
        assert result1.score > result2.score


class TestFuzzyFilter:
    """Tests for fuzzy_filter function."""

    def test_empty_query_returns_all(self) -> None:
        """Empty query should return all items."""
        items = ["aaa", "bbb", "ccc"]
        result = fuzzy_filter("", items)
        assert result == items

    def test_filter_matching_items(self) -> None:
        """Should filter to only matching items."""
        items = ["test-one", "test-two", "other"]
        result = fuzzy_filter("test", items)
        assert "test-one" in result
        assert "test-two" in result
        assert "other" not in result

    def test_filter_sorts_by_score(self) -> None:
        """Results should be sorted by score."""
        items = ["abc-test", "test", "test-xyz"]
        result = fuzzy_filter("test", items)
        # Exact match "test" should be first due to highest score
        assert result[0] == "test"

    def test_real_aws_profiles(self) -> None:
        """Test with realistic AWS profile names."""
        profiles = [
            "default",
            "vzlz-kahunabe-cpe-test",
            "vzlz-kahunabe-cpe-test-readonly",
            "vzlz-kahunabe-cpe-prod",
            "eshop-preprod",
            "eshop-prod",
        ]

        # Test vztest
        result = fuzzy_filter("vztest", profiles)
        assert "vzlz-kahunabe-cpe-test" in result
        assert "vzlz-kahunabe-cpe-test-readonly" in result
        assert "vzlz-kahunabe-cpe-prod" not in result
        assert "eshop-preprod" not in result

        # Test cpetest
        result = fuzzy_filter("cpetest", profiles)
        assert "vzlz-kahunabe-cpe-test" in result
        assert "vzlz-kahunabe-cpe-test-readonly" in result

        # Test eshpreprod
        result = fuzzy_filter("eshpreprod", profiles)
        assert "eshop-preprod" in result
        assert "eshop-prod" not in result

    def test_empty_list(self) -> None:
        """Empty list should return empty."""
        result = fuzzy_filter("test", [])
        assert result == []

    def test_no_matches(self) -> None:
        """No matches should return empty list."""
        items = ["aaa", "bbb", "ccc"]
        result = fuzzy_filter("xyz", items)
        assert result == []
