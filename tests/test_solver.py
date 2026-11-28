# tests for henrys csp solver, run on the real data and the scenario files
from src.knowledge.constraints import build_csp_inputs
from src.knowledge.knowledge_base import load_events, load_venues
from src.reasoning.CSP_integrated_with_contraints import (
    CSP, backtracking, forward_checking, select_unassigned_variable,
    validate_schedule)
from tests.helpers import DATA_DIR, SCENARIOS, solve


# ---- end to end on the main data ----

def test_main_data_gives_full_valid_schedule():
    events, venues, problem, domains, solution, score = solve(DATA_DIR)
    assert solution is not None
    assert len(solution) == len(events)
    assert validate_schedule(problem, solution)


def test_main_schedule_breaks_no_hard_rules():
    # check every rule again here instead of trusting the solver
    events, venues, problem, domains, solution, score = solve(DATA_DIR)
    rooms = {v.id: v for v in venues}
    for event in events:
        venue_id, slot = solution[event.id]
        room = rooms[venue_id]
        assert event.attendees <= room.capacity
        assert event.required_features.issubset(room.features)
        assert slot in room.available_slots
    # no room used twice at the same time
    used = list(solution.values())
    assert len(used) == len(set(used))


def test_score_is_unused_seats():
    events, venues, problem, domains, solution, score = solve(DATA_DIR)
    rooms = {v.id: v for v in venues}
    expected = sum(rooms[solution[e.id][0]].capacity - e.attendees for e in events)
    assert score == expected


def test_original_five_events_score():
    # the first dataset eric made, henry got 220 for it
    *_, solution, score = solve(SCENARIOS / "original_5_events")
    assert solution is not None
    assert score == 220


# ---- cases with no answer ----

def test_organiser_clash_has_no_schedule():
    # two seminars, same lecturer, only one time slot
    *_, solution, score = solve(SCENARIOS / "organiser_clash")
    assert solution is None
    assert score == float("inf")


def test_validate_schedule_rejects_missing_or_bad():
    events, venues, problem, domains, solution, score = solve(SCENARIOS / "original_5_events")
    assert not validate_schedule(problem, None)
    # take one event out
    partial = dict(solution)
    partial.pop("E1")
    assert not validate_schedule(problem, partial)
    # put two events in the same room at the same time
    clash = dict(solution)
    clash["E3"] = clash["E2"]
    assert not validate_schedule(problem, clash)


# ---- the search parts on their own ----

def small_problem():
    events = load_events(SCENARIOS / "original_5_events" / "events.json")
    venues = load_venues(SCENARIOS / "original_5_events" / "venues.json")
    variables, domains, constraint, attendance, capacity = build_csp_inputs(events, venues)
    return CSP(variables, domains, constraint), domains


def test_mrv_picks_most_constrained_event():
    problem, domains = small_problem()
    picked = select_unassigned_variable(problem, {}, domains)
    smallest = min(len(options) for options in domains.values())
    assert len(domains[picked]) == smallest


def test_forward_checking_removes_taken_slots():
    problem, domains = small_problem()
    # E1 and E2 are both Dr Smith, so once E1 is at Mon-11:00, E2 cant be then
    assignment = {"E1": ("V1", "Mon-11:00")}
    new_domains = forward_checking(problem, assignment, domains)
    assert all(slot != "Mon-11:00" for venue, slot in new_domains["E2"])
    # E4 is for ALL groups so it also cant be at Mon-11:00
    assert all(slot != "Mon-11:00" for venue, slot in new_domains["E4"])


def test_forward_checking_finds_dead_end():
    events = load_events(SCENARIOS / "organiser_clash" / "events.json")
    venues = load_venues(SCENARIOS / "organiser_clash" / "venues.json")
    variables, domains, constraint, *_ = build_csp_inputs(events, venues)
    problem = CSP(variables, domains, constraint)
    assert forward_checking(problem, {"E1": ("V1", "Mon-09:00")}, domains) is None


def test_backtracking_leaves_assignment_empty():
    # it should undo everything it tried
    problem, domains = small_problem()
    events = load_events(SCENARIOS / "original_5_events" / "events.json")
    venues = load_venues(SCENARIOS / "original_5_events" / "venues.json")
    *_, attendance, capacity = build_csp_inputs(events, venues)
    assignment = {}
    backtracking(problem, assignment, domains, attendance, capacity)
    assert assignment == {}
