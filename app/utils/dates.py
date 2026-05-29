from datetime import datetime, timezone


def ensure_utc(value: datetime | None) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def format_human_date(value: datetime | None) -> str:
    if value is None:
        return "не указано"
    value = ensure_utc(value)
    return value.strftime("%d.%m.%Y %H:%M UTC")
