"""Same-Sunday kickoff flex must not fail schedule proof.

The reviewed interval still has to cover that Sunday. A different date, a
morning kickoff, and the 1:00–4:30 PM slate window stay exact.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

from loader.dk_lobby import sunday_afternoon
from loader.schedule_proof import _timing

ET = ZoneInfo("America/New_York")


def _et(year, month, day, hour, minute):
    return datetime(year, month, day, hour, minute, tzinfo=ET)


def _record(game_id, gameday, gametime):
    return {
        "game_id": game_id,
        "gameday": gameday,
        "gametime": gametime,
        "weekday": "Sunday",
    }


def _payload(game_id, start, end):
    return {
        "planned_fixtures": [
            {
                "game_id": game_id,
                "possible_playing_from": start,
                "possible_playing_until": end,
            }
        ]
    }


def test_same_sunday_flex_stays_inside_a_reviewed_sunday():
    """Week 12 LV@CLE moved 13:00 → 20:20 and blocked later captures."""
    game_id = "2026_12_LV_CLE"
    # Slot that contained the original 1:00 PM listing and not 8:20 PM.
    payload = _payload(
        game_id,
        "2026-11-29T13:00:00-05:00",
        "2026-11-29T16:30:00-05:00",
    )
    records = [_record(game_id, "2026-11-29", "20:20")]
    assert _timing(payload, records, datetime(2026, 12, 6).date()) is None


def test_sunday_flex_does_not_cover_another_day_or_morning():
    game_id = "2026_12_LV_CLE"
    payload = _payload(
        game_id,
        "2026-11-29T13:00:00-05:00",
        "2026-11-29T16:30:00-05:00",
    )
    monday = [_record(game_id, "2026-11-30", "20:15")]
    morning = [_record(game_id, "2026-11-29", "09:30")]
    other_week = _payload(
        game_id,
        "2027-01-10T13:00:00-05:00",
        "2027-01-10T16:30:00-05:00",
    )
    target = datetime(2026, 12, 6).date()
    assert _timing(payload, monday, target) == "timing_outside_bounds"
    assert _timing(payload, morning, target) == "timing_outside_bounds"
    assert (
        _timing(other_week, [_record(game_id, "2026-11-29", "20:20")], target)
        == "timing_outside_bounds"
    )


def test_afternoon_slate_window_stays_exact():
    assert sunday_afternoon(_et(2026, 12, 6, 16, 25)) is True
    assert sunday_afternoon(_et(2026, 12, 6, 16, 31)) is False
    assert sunday_afternoon(_et(2026, 12, 6, 20, 20)) is False
    assert sunday_afternoon(_et(2026, 12, 3, 20, 15)) is False
