"""Turning measurements into green / yellow / red, and combining modules."""

_ORDER = {None: 0, "green": 1, "yellow": 2, "red": 3}


def worst(statuses) -> str:
    """Overall colour = the most serious module colour (None if none assessed)."""
    statuses = list(statuses)
    if not statuses:
        return None
    return max(statuses, key=lambda s: _ORDER.get(s, 0))


def low_is_bad(value, yellow_below, red_below):
    """For values where small is worrying (e.g. angle of progression)."""
    if value is None or (yellow_below is None and red_below is None):
        return None
    if red_below is not None and value < red_below:
        return "red"
    if yellow_below is not None and value < yellow_below:
        return "yellow"
    return "green"


def high_is_bad(value, yellow_above, red_above):
    """For values where large is worrying (e.g. |GA by size - GA by dates|)."""
    if value is None or (yellow_above is None and red_above is None):
        return None
    if red_above is not None and value > red_above:
        return "red"
    if yellow_above is not None and value > yellow_above:
        return "yellow"
    return "green"
