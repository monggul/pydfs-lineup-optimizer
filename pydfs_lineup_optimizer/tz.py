_TIMEZONE = 'US/Eastern'
_USE_CLOCK = True


def set_timezone(tz_name: str):
    global _TIMEZONE
    _TIMEZONE = tz_name


def get_timezone() -> str:
    return _TIMEZONE


def set_use_clock(use_clock: bool):
    """False: a game counts as started only when GameInfo.game_started is set
    (e.g. from the site's API); start times and the machine clock are ignored."""
    global _USE_CLOCK
    _USE_CLOCK = use_clock


def get_use_clock() -> bool:
    return _USE_CLOCK
