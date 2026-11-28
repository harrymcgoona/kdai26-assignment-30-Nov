# data pipeline - checks the json files before anything gets loaded
# the idea is to catch bad data early with a clear message
# instead of the solver crashing or quietly giving no schedule

import json
from pathlib import Path

from src.knowledge.knowledge_base import RULES, load_events, load_venues
from src.knowledge.constraints import build_domains

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"

VENUE_FIELDS = ["id", "name", "capacity", "features", "available_slots"]
EVENT_FIELDS = ["id", "name", "event_type", "attendees", "organiser", "group"]

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]

# the event types the rules know about, eg "type:lab" -> "lab"
KNOWN_EVENT_TYPES = set()
for conditions, conclusion in RULES:
    for c in conditions:
        if c.startswith("type:"):
            KNOWN_EVENT_TYPES.add(c[len("type:"):])


def valid_slot(slot):
    # slots look like "Mon-09:00"
    parts = slot.split("-")
    if len(parts) != 2 or parts[0] not in DAYS:
        return False
    time = parts[1].split(":")
    if len(time) != 2 or not time[0].isdigit() or not time[1].isdigit():
        return False
    return 0 <= int(time[0]) <= 23 and 0 <= int(time[1]) <= 59


def check_ids(rows, label):
    # every id has to be there and be different
    errors = []
    seen = set()
    for row in rows:
        row_id = row.get("id")
        if row_id in seen:
            errors.append(label + " id " + str(row_id) + " is used more than once")
        seen.add(row_id)
    return errors


def check_venue_rows(rows):
    errors = []
    for i, row in enumerate(rows):
        name = "venue " + str(row.get("id", "#" + str(i)))
        missing = [f for f in VENUE_FIELDS if f not in row]
        if missing:
            errors.append(name + " is missing " + ", ".join(missing))
            continue
        cap = row["capacity"]
        # bool counts as int in python so check for it separately
        if not isinstance(cap, int) or isinstance(cap, bool) or cap <= 0:
            errors.append(name + " capacity should be a number above 0")
        if not isinstance(row["features"], list):
            errors.append(name + " features should be a list")
        if not row["available_slots"]:
            errors.append(name + " has no available slots")
        for slot in row["available_slots"]:
            if not valid_slot(slot):
                errors.append(name + " has a badly written slot: " + str(slot))
    errors += check_ids(rows, "venue")
    return errors


def check_event_rows(rows):
    errors = []
    for i, row in enumerate(rows):
        name = "event " + str(row.get("id", "#" + str(i)))
        missing = [f for f in EVENT_FIELDS if f not in row]
        if missing:
            errors.append(name + " is missing " + ", ".join(missing))
            continue
        people = row["attendees"]
        if not isinstance(people, int) or isinstance(people, bool) or people <= 0:
            errors.append(name + " attendees should be a number above 0")
        if row["event_type"] not in KNOWN_EVENT_TYPES:
            errors.append(name + " has unknown event type: " + str(row["event_type"]))
        if not str(row["organiser"]).strip():
            errors.append(name + " has no organiser")
        if not isinstance(row.get("extra_features", []), list):
            errors.append(name + " extra_features should be a list")
    errors += check_ids(rows, "event")
    return errors


def events_with_no_options(events, venues):
    # an event with no room that fits means there can never be a schedule
    # better to say which one is the problem than just "no solution"
    domains = build_domains(events, venues)
    return [event_id for event_id, options in domains.items() if len(options) == 0]


def load_data(folder=DATA_DIR):
    # main function for the pipeline
    # checks both files, then loads them with erics loaders
    folder = Path(folder)
    with open(folder / "venues.json") as f:
        venue_rows = json.load(f)
    with open(folder / "events.json") as f:
        event_rows = json.load(f)

    errors = check_venue_rows(venue_rows) + check_event_rows(event_rows)
    if errors:
        raise ValueError("problems in the data:\n - " + "\n - ".join(errors))

    venues = load_venues(folder / "venues.json")
    events = load_events(folder / "events.json")

    stuck = events_with_no_options(events, venues)
    if stuck:
        raise ValueError("no venue can hold these events: " + ", ".join(stuck))

    return events, venues


def print_summary(events, venues):
    # handy for the demo, shows what got loaded and how many options each event has
    domains = build_domains(events, venues)
    print("loaded", len(events), "events and", len(venues), "venues")
    for event in events:
        needs = ", ".join(sorted(event.required_features))
        print(" ", event.id, event.name, "-", event.attendees, "people, needs:",
              needs, "-", len(domains[event.id]), "options")


if __name__ == "__main__":
    # python -m src.input.data_validation
    events, venues = load_data()
    print_summary(events, venues)
