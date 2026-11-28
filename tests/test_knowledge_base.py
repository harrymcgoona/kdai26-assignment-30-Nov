# tests for erics knowledge base - the rules and the loaders
from src.knowledge.knowledge_base import (
    forward_chaining, infer_required_features, load_events, load_venues)
from tests.helpers import DATA_DIR


# ---- forward chaining ----

def test_lab_needs_computers_and_power():
    # lab -> computers, then computers -> power_sockets (two steps)
    facts = forward_chaining({"type:lab"})
    assert "needs:computers" in facts
    assert "needs:power_sockets" in facts


def test_guest_talk_chains_to_sound_system():
    facts = forward_chaining({"type:guest_talk"})
    assert "needs:microphone" in facts
    assert "needs:sound_system" in facts


def test_forward_chaining_keeps_original_facts():
    facts = forward_chaining({"type:seminar"})
    assert "type:seminar" in facts


def test_no_rule_matches_adds_nothing():
    assert forward_chaining({"something:random"}) == {"something:random"}


# ---- working out what a room needs ----

def test_small_lecture_only_needs_projector():
    assert infer_required_features("lecture", 50) == frozenset({"projector"})


def test_big_event_needs_wheelchair_access():
    # 100 or more people counts as large
    assert "wheelchair_access" in infer_required_features("lecture", 100)
    assert "wheelchair_access" not in infer_required_features("lecture", 99)


def test_extra_features_get_added():
    needs = infer_required_features("seminar", 20, ["whiteboard"])
    assert needs == frozenset({"projector", "whiteboard"})


def test_exam_needs_exam_desks():
    assert "exam_desks" in infer_required_features("exam", 30)


# ---- loading ----

def test_load_venues_from_real_data():
    venues = load_venues(DATA_DIR / "venues.json")
    assert len(venues) == 8
    hall = next(v for v in venues if v.id == "V8")
    assert hall.capacity == 300
    assert "exam_desks" in hall.features


def test_load_events_works_out_needs():
    events = load_events(DATA_DIR / "events.json")
    assert len(events) == 10
    lab = next(e for e in events if e.name == "Python Lab")
    assert lab.required_features == frozenset({"computers", "power_sockets"})
