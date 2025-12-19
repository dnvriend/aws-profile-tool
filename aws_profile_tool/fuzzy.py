"""Fuzzy subsequence matching for profile filtering.

Implements sublime-style fuzzy matching where query characters must appear
in order in the target string, but not necessarily contiguous.

Examples:
    - "vztest" matches "vzlz-kahunabe-cpe-test" (v-z...test)
    - "cpetest" matches "vzlz-kahunabe-cpe-test" (cpe...test)
    - "eshpreprod" matches "eshop-preprod" (esh...preprod)
"""

from dataclasses import dataclass


@dataclass
class FuzzyMatch:
    """Result of a fuzzy match with score for ranking."""

    text: str
    score: int
    matched_indices: list[int]


def fuzzy_match(query: str, text: str) -> FuzzyMatch | None:
    """Check if query fuzzy-matches text and return match with score.

    Characters in query must appear in text in the same order,
    but not necessarily contiguous.

    Scoring:
        - Base: 1 point per matched character
        - Bonus +5: Match at start of text
        - Bonus +3: Match after word boundary (-, _, space)
        - Bonus +2: Consecutive matches
        - Bonus +1: Case-sensitive match

    Args:
        query: The search query (e.g., "vztest")
        text: The text to match against (e.g., "vzlz-kahunabe-cpe-test")

    Returns:
        FuzzyMatch if query matches text, None otherwise
    """
    if not query:
        return FuzzyMatch(text=text, score=0, matched_indices=[])

    query_lower = query.lower()
    text_lower = text.lower()
    query_len = len(query_lower)
    text_len = len(text_lower)

    # Quick check: query can't be longer than text
    if query_len > text_len:
        return None

    # Find match indices using greedy algorithm with backtracking
    matched_indices = _find_best_match(query_lower, text_lower)
    if matched_indices is None:
        return None

    # Calculate score
    score = _calculate_score(query, text, matched_indices)

    return FuzzyMatch(text=text, score=score, matched_indices=matched_indices)


def _find_best_match(query: str, text: str) -> list[int] | None:
    """Find the best matching indices for query in text.

    Uses a greedy approach that prefers word-boundary matches.
    """
    # Find all possible positions for each query character
    positions: list[list[int]] = []
    for qchar in query:
        char_positions = [i for i, tchar in enumerate(text) if tchar == qchar]
        if not char_positions:
            return None
        positions.append(char_positions)

    # Greedy forward match preferring word boundaries
    indices: list[int] = []
    min_pos = 0

    for qi, char_positions in enumerate(positions):
        # Find valid positions (after previous match)
        valid = [p for p in char_positions if p >= min_pos]
        if not valid:
            return None

        # Prefer word boundary matches
        best_pos = valid[0]
        for pos in valid:
            if _is_word_boundary(text, pos):
                best_pos = pos
                break
            # Also prefer consecutive matches
            if indices and pos == indices[-1] + 1:
                best_pos = pos
                break

        indices.append(best_pos)
        min_pos = best_pos + 1

    return indices


def _is_word_boundary(text: str, pos: int) -> bool:
    """Check if position is at a word boundary."""
    if pos == 0:
        return True
    prev_char = text[pos - 1]
    return prev_char in "-_. "


def _calculate_score(query: str, text: str, indices: list[int]) -> int:
    """Calculate match score based on match quality."""
    score = len(indices)  # Base: 1 per match

    for i, idx in enumerate(indices):
        # Bonus for start of text
        if idx == 0:
            score += 5

        # Bonus for word boundary
        elif _is_word_boundary(text, idx):
            score += 3

        # Bonus for consecutive matches
        if i > 0 and idx == indices[i - 1] + 1:
            score += 2

        # Bonus for case match
        if query[i] == text[idx]:
            score += 1

    return score


def fuzzy_filter(query: str, items: list[str]) -> list[str]:
    """Filter and sort items by fuzzy match score.

    Args:
        query: Search query
        items: List of strings to filter

    Returns:
        Filtered list sorted by match score (best first)
    """
    if not query:
        return items

    matches: list[FuzzyMatch] = []
    for item in items:
        match = fuzzy_match(query, item)
        if match:
            matches.append(match)

    # Sort by score descending, then alphabetically
    matches.sort(key=lambda m: (-m.score, m.text))

    return [m.text for m in matches]
