def classify_intent(question):

    q = question.lower()

    # ----------------------------
    # COMPARISON (HIGH PRIORITY)
    # ----------------------------
    if (
        "compare" in q
        or "vs" in q
    ):
        return "comparison_analysis"

    # ----------------------------
    # SURFACE ANALYSIS
    # ----------------------------
    if (
        "surface" in q
        or "court" in q
        or "hard" in q
        or "clay" in q
        or "grass" in q
    ):
        return "surface_analysis"

    # ----------------------------
    # OPPONENT ANALYSIS
    # ----------------------------
    if (
        "opponent" in q
        or "against" in q
        or "player" in q
        or "best opponent" in q
        or "worst opponent" in q
    ):
        return "opponent_analysis"

    # ----------------------------
    # RANKING ANALYSIS
    # ----------------------------
    if (
        "ranking" in q
        or "rank" in q
        or "trend" in q
    ):
        return "ranking_analysis"

    # ----------------------------
    # TOURNAMENT ANALYSIS
    # ----------------------------
    if (
        "tournament" in q
        or "grand slam" in q
        or "event" in q
        or "open" in q
    ):
        return "tournament_analysis"
    # ----------------------------
    # WIN RATE ANALYSIS
    # ----------------------------
    if (
        "win rate" in q
        or "performance" in q
        or "wins" in q
        or "losses" in q
    ):
        return "win_rate_analysis"

    # ----------------------------
    # UNKNOWN
    # ----------------------------
    return "unknown"