_TIMEZONE = 'US/Eastern'
_USE_CLOCK = True


def set_timezone(tz_name: str):
    global _TIMEZONE
    _TIMEZONE = tz_name


def get_timezone() -> str:
    return _TIMEZONE


def set_use_clock(use_clock: bool) -> None:
    global _USE_CLOCK
    _USE_CLOCK = bool(use_clock)


def get_use_clock() -> bool:
    return _USE_CLOCK
