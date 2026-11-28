# tests for the data pipeline checks (src/input/data_validation.py)
import json

import pytest

from src.input.data_validation import (
    check_event_rows, check_venue_rows, load_data, valid_slot)
from tests.helpers import DATA_DIR, SCENARIOS


def good_venue():
    return {"id": "V1", "name": "Room", "capacity": 30,
            "features": ["projector"], "available_slots": ["Mon-09:00"]}


def good_event():
    return {"id": "E1", "name": "Seminar", "event_type": "seminar", "attendees": 20,
            "organiser": "Dr A", "group": "G1", "extra_features": []}


# ---- slots ----

def test_valid_slots():
    assert valid_slot("Mon-09:00")
    assert valid_slot("Fri-14:30")


def test_bad_slots():
    assert not valid_slot("Monday-09:00")
    assert not valid_slot("Mon 09:00")
    assert not valid_slot("Mon-25:00")
    assert not valid_slot("Sat-09:00")


# ---- venue rows ----

def test_good_venue_has_no_errors():
    assert check_venue_rows([good_venue()]) == []


def test_venue_missing_field():
    row = good_venue()
    del row["capacity"]
    errors = check_venue_rows([row])
    assert len(errors) == 1
    assert "capacity" in errors[0]


def test_venue_bad_capacity():
    for bad in [0, -5, "thirty", True]:
        row = good_venue()
        row["capacity"] = bad
        assert check_venue_rows([row]) != []


def test_venue_bad_slot():
    row = good_venue()
    row["available_slots"] = ["Mon-9am"]
    assert "slot" in check_venue_rows([row])[0]


def test_duplicate_venue_ids():
    errors = check_venue_rows([good_venue(), good_venue()])
    assert any("more than once" in e for e in errors)


# ---- event rows ----

def test_good_event_has_no_errors():
    assert check_event_rows([good_event()]) == []


def test_unknown_event_type():
    row = good_event()
    row["event_type"] = "party"
    assert "unknown event type" in check_event_rows([row])[0]


def test_bad_attendees():
    row = good_event()
    row["attendees"] = -1
    assert check_event_rows([row]) != []


def test_extra_features_optional():
    row = good_event()
    del row["extra_features"]
    assert check_event_rows([row]) == []


# ---- loading whole folders ----

def test_real_data_loads():
    events, venues = load_data(DATA_DIR)
    assert len(events) == 10
    assert len(venues) == 8


def test_every_scenario_file_passes_the_checks():
    # all the json in data/ should be clean, even the ones with no solution
    for folder in [DATA_DIR] + sorted(p for p in SCENARIOS.iterdir() if p.is_dir()):
        venues = json.load(open(folder / "venues.json"))
        events = json.load(open(folder / "events.json"))
        assert check_venue_rows(venues) == [], folder.name
        assert check_event_rows(events) == [], folder.name


def test_event_too_big_for_any_room_is_reported():
    with pytest.raises(ValueError, match="E1"):
        load_data(SCENARIOS / "no_room_big_enough")


def test_broken_file_gives_clear_error(tmp_path):
    (tmp_path / "venues.json").write_text(json.dumps([good_venue()]))
    bad = good_event()
    bad["attendees"] = "lots"
    (tmp_path / "events.json").write_text(json.dumps([bad]))
    with pytest.raises(ValueError, match="attendees"):
        load_data(tmp_path)
