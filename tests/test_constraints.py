# tests for the constraint functions and building the domains
from src.knowledge.constraints import (
    build_domains, fits_capacity, has_features, make_scheduling_constraint,
    no_double_booked_venue, no_person_clash)
from src.knowledge.knowledge_base import Event, Venue


def make_event(id, attendees=20, organiser="Dr A", group="G1", needs=("projector",)):
    return Event(id, "Event " + id, "seminar", attendees, organiser, group, frozenset(needs))


def make_venue(id, capacity=30, features=("projector",), slots=("Mon-09:00",)):
    return Venue(id, "Room " + id, capacity, frozenset(features), frozenset(slots))


# ---- single event rules ----

def test_fits_capacity():
    room = make_venue("V1", capacity=30)
    assert fits_capacity(make_event("E1", attendees=30), room)   # exactly full is ok
    assert not fits_capacity(make_event("E2", attendees=31), room)


def test_has_features():
    room = make_venue("V1", features=("projector", "whiteboard"))
    assert has_features(make_event("E1", needs=("projector",)), room)
    assert not has_features(make_event("E2", needs=("computers",)), room)


# ---- pair rules ----

def test_same_room_same_time_not_allowed():
    assert not no_double_booked_venue(("V1", "Mon-09:00"), ("V1", "Mon-09:00"))
    assert no_double_booked_venue(("V1", "Mon-09:00"), ("V1", "Mon-11:00"))
    assert no_double_booked_venue(("V1", "Mon-09:00"), ("V2", "Mon-09:00"))


def test_same_organiser_cant_be_in_two_places():
    e1 = make_event("E1", organiser="Dr A", group="G1")
    e2 = make_event("E2", organiser="Dr A", group="G2")
    assert not no_person_clash(e1, ("V1", "Mon-09:00"), e2, ("V2", "Mon-09:00"))
    assert no_person_clash(e1, ("V1", "Mon-09:00"), e2, ("V2", "Mon-11:00"))


def test_same_group_cant_be_in_two_places():
    e1 = make_event("E1", organiser="Dr A", group="G1")
    e2 = make_event("E2", organiser="Dr B", group="G1")
    assert not no_person_clash(e1, ("V1", "Mon-09:00"), e2, ("V2", "Mon-09:00"))


def test_all_group_clashes_with_everyone():
    talk = make_event("E1", organiser="Dr A", group="ALL")
    other = make_event("E2", organiser="Dr B", group="G7")
    assert not no_person_clash(talk, ("V1", "Mon-09:00"), other, ("V2", "Mon-09:00"))


def test_different_people_same_time_is_fine():
    e1 = make_event("E1", organiser="Dr A", group="G1")
    e2 = make_event("E2", organiser="Dr B", group="G2")
    assert no_person_clash(e1, ("V1", "Mon-09:00"), e2, ("V2", "Mon-09:00"))


def test_combined_constraint_checks_both_rules():
    e1 = make_event("E1", organiser="Dr A", group="G1")
    e2 = make_event("E2", organiser="Dr B", group="G2")
    check = make_scheduling_constraint([e1, e2])
    assert check("E1", ("V1", "Mon-09:00"), "E2", ("V2", "Mon-09:00"))
    assert not check("E1", ("V1", "Mon-09:00"), "E2", ("V1", "Mon-09:00"))


# ---- domains ----

def test_domains_drop_rooms_that_dont_fit():
    small = make_venue("V1", capacity=10, slots=("Mon-09:00",))
    big = make_venue("V2", capacity=50, slots=("Mon-09:00", "Tue-09:00"))
    no_projector = make_venue("V3", capacity=50, features=(), slots=("Mon-09:00",))
    domains = build_domains([make_event("E1", attendees=20)], [small, big, no_projector])
    assert domains["E1"] == [("V2", "Mon-09:00"), ("V2", "Tue-09:00")]


def test_domain_empty_when_nothing_fits():
    domains = build_domains([make_event("E1", attendees=500)], [make_venue("V1")])
    assert domains["E1"] == []
