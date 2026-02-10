"""Task 1: Calculate person's age from birth date, precise to the day."""

from datetime import date


def calculate_age(birthdate: date, today: date | None = None) -> dict:
    """Calculate age in years, months, and days from a birth date.

    Returns a dict with keys: years, months, days, formatted.
    """
    if today is None:
        today = date.today()

    if birthdate > today:
        raise ValueError("Birth date cannot be in the future")

    years = today.year - birthdate.year
    months = today.month - birthdate.month
    days = today.day - birthdate.day

    if days < 0:
        months -= 1
        # Get the last day of the previous month
        prev_month = today.month - 1 if today.month > 1 else 12
        prev_year = today.year if today.month > 1 else today.year - 1
        if prev_month in (1, 3, 5, 7, 8, 10, 12):
            days_in_prev = 31
        elif prev_month in (4, 6, 9, 11):
            days_in_prev = 30
        else:
            # February
            if prev_year % 4 == 0 and (prev_year % 100 != 0 or prev_year % 400 == 0):
                days_in_prev = 29
            else:
                days_in_prev = 28
        days += days_in_prev

    if months < 0:
        years -= 1
        months += 12

    formatted = f"{years} years, {months} months, {days} days"
    return {"years": years, "months": months, "days": days, "formatted": formatted}


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        bd = date.fromisoformat(sys.argv[1])
    else:
        bd = date(1998, 5, 20)

    result = calculate_age(bd)
    print(f"Birth date: {bd}")
    print(f"Age: {result['formatted']}")
