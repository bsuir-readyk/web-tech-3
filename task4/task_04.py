"""Task 04 - SmartDate class.

Parses a date string and provides utility methods.
"""

import calendar
from datetime import datetime


class SmartDate:
    """Smart date wrapper with weekend check, distance calculation, and leap year check."""

    def __init__(self, date_string: str):
        self.date = datetime.strptime(date_string, "%Y-%m-%d")

    def is_weekend(self) -> bool:
        """Check if the date falls on a weekend (Saturday=5, Sunday=6)."""
        return self.date.weekday() >= 5

    def distance_to_today(self, unit: str = "days") -> float:
        """Calculate the absolute distance from this date to today."""
        now = datetime.now()
        delta = abs(now - self.date)
        total_seconds = delta.total_seconds()

        match unit:
            case "days":
                return round(total_seconds / 86400, 2)
            case "hours":
                return round(total_seconds / 3600, 2)
            case "minutes":
                return round(total_seconds / 60, 2)
            case "seconds":
                return round(total_seconds, 2)
            case _:
                raise ValueError(f"Unknown unit '{unit}'. Use days, hours, minutes, or seconds.")

    def is_leap_year(self) -> bool:
        """Check if the date's year is a leap year."""
        return calendar.isleap(self.date.year)

    def to_dict(self, unit: str = "days") -> dict:
        """Return all info as a dict."""
        return {
            "date": self.date.strftime("%Y-%m-%d"),
            "weekday": self.date.strftime("%A"),
            "is_weekend": self.is_weekend(),
            "is_leap_year": self.is_leap_year(),
            "distance_to_today": {
                "value": self.distance_to_today(unit),
                "unit": unit,
            },
        }


def demo(date_string: str = "2024-03-15", unit: str = "days") -> dict:
    """Create a SmartDate and return its info."""
    sd = SmartDate(date_string)
    return sd.to_dict(unit)


if __name__ == "__main__":
    import json
    import sys

    date_str = sys.argv[1] if len(sys.argv) > 1 else "2024-03-15"
    u = sys.argv[2] if len(sys.argv) > 2 else "days"
    print(json.dumps(demo(date_str, u), indent=2))
