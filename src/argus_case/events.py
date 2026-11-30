"""Known event boundary for the Enron 2001 analysis.

Enron's press release dated Tuesday, 14 August 2001 announced Jeffrey
Skilling's resignation and Kenneth Lay's return as President and CEO:
https://sechistorical.org/wp-content/uploads/2001_0814_SkillingResignation.pdf

Weeks in `weekly_metrics` start on Monday. The week of 13 August therefore
contains the event itself, so it is excluded from both sides. The first full
post-event week starts on 20 August 2001.
"""

from __future__ import annotations

import pandas as pd

EVENT_DATE = "2001-08-14"
EVENT_WEEK = "2001-08-13"
SPLIT_DATE = "2001-08-20"

# Public Enron addresses used only transiently to define transition exposure.
# They are never written to outputs; the event table carries booleans.
EXECUTIVE_EMAILS = frozenset(
    {
        "kenneth.lay@enron.com",
        "jeff.skilling@enron.com",
        "jeffrey.skilling@enron.com",
    }
)


def is_executive(email: str) -> bool:
    return email.strip().lower() in EXECUTIVE_EMAILS


def clean_weekly(weekly: pd.DataFrame) -> pd.DataFrame:
    """Drop the event-containing weekly bucket from a pre/post comparison."""
    event_week = pd.Timestamp(EVENT_WEEK, tz="UTC")
    return weekly.loc[weekly["week"] != event_week].copy()
