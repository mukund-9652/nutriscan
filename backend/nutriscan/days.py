from datetime import date, timedelta


def local_day(value):
    """The person's own date, sent by the phone. The server's clock is in UTC, up to a day away."""
    today = date.today()
    try:
        day = date.fromisoformat(str(value))
    except ValueError:
        return today
    return day if abs(day - today) <= timedelta(days=1) else today
