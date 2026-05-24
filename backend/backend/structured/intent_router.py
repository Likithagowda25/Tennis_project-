def detect_intent(question):

    q = question.lower()
    if (
        "total players" in q
        or "how many players" in q
        or "number of players" in q
        or "total opponents" in q
        or "how many opponents" in q
        or "number of opponents" in q

    ):
        return "player_count_analysis"
    
    # ----------------------------
    # OPPONENT / PLAYER NAME
    # high priority because questions contain "against"
    # ----------------------------
    if (
        "against" in q
        or " vs " in f" {q} "
        or "opponent" in q
    ):
        return "opponent_analysis"

    # ----------------------------
    # COMPARISON
    # ----------------------------
    if (
        "compare all surface" in q
        or "compare all surfaces" in q
        or "all surface" in q
        or "all surfaces" in q
        or "how many surfaces" in q
        or "number of surfaces" in q
        or "total number of surfaces" in q
    ):
        return "surface_analysis"
    if "compare" in q:
        return "comparison_analysis"

    # ----------------------------
    # TOURNAMENT
    # ----------------------------
    if (
        "tournament" in q
        or "event" in q
        or "open" in q
        or "wimbledon" in q
        or "australian open" in q
        or "us open" in q
        or "french open" in q
        or "atp finals" in q
        or "davis cup" in q
        or "challenger" in q
    ):
        return "tournament_analysis"

    # ----------------------------
    # RANKING
    # ----------------------------
    if (
        "ranking" in q
        or "rank" in q
    ):
        return "ranking_analysis"

    # ----------------------------
    # WIN RATE / OVERALL STATS
    # ----------------------------
    if (
        "win rate" in q
        or "win percentage" in q
        or "overall" in q
        or "wins and losses" in q
        or "match statistics" in q
        or "match stats" in q
    ):
        return "win_rate_analysis"

    # ----------------------------
    # SURFACE BEST/WORST
    # ----------------------------
    if (
        "best surface" in q
        or "worst surface" in q
        or "all surfaces" in q
        or "all surface" in q
    ):
        return "surface_analysis"

    # ----------------------------
    # TOP PLAYERS
    # ----------------------------
    if "top" in q:
        return "top_player_analysis"
    
    # ----------------------------
    # SURFACE ANALYSIS
    # ----------------------------
    from backend.structured.validator import normalize_surface

    words = q.split()

    for word in words:
        if normalize_surface(word):
            return "surface_analysis"

    # ----------------------------
    # BEST / WORST
    # ----------------------------
    if (
        "best" in q
        or "worst" in q
    ):
        return "best_worst_analysis"

    return "general_analysis"