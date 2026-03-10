"""SM-2 spaced repetition algorithm adapted for UPSC revision scheduling."""

from datetime import date, timedelta


def sm2_update(
    quality: int,
    repetitions: int,
    interval_days: int,
    ease_factor: float,
) -> tuple[int, int, float, date]:
    """
    SM-2 algorithm update.

    Args:
        quality: 0-5 rating (0=complete blackout, 5=perfect recall)
        repetitions: number of consecutive correct recalls
        interval_days: current interval
        ease_factor: current easiness factor (≥ 1.3)

    Returns:
        (new_repetitions, new_interval, new_ease_factor, next_review_date)
    """
    if quality < 3:
        # Failed recall – reset
        repetitions = 0
        interval_days = 1
    else:
        repetitions += 1
        if repetitions == 1:
            interval_days = 1
        elif repetitions == 2:
            interval_days = 3
        elif repetitions == 3:
            interval_days = 7
        else:
            interval_days = int(interval_days * ease_factor)

    # Update ease factor
    ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    ease_factor = max(1.3, ease_factor)

    # Cap interval at 180 days (6 months) for UPSC yearly cycle
    interval_days = min(interval_days, 180)

    next_date = date.today() + timedelta(days=interval_days)
    return repetitions, interval_days, round(ease_factor, 2), next_date


# UPSC-specific interval suggestions
UPSC_REVISION_BUCKETS = {
    "current_affairs": [1, 3, 7, 15, 30],      # Frequent revision for CA
    "static_concept": [1, 3, 7, 15, 30, 60],   # Standard SM-2
    "pyq_pattern": [1, 7, 30, 60, 120],         # PYQ patterns need long-term retention
    "ethics_case": [1, 3, 7, 14, 30],           # Ethics cases need scenario recall
}
