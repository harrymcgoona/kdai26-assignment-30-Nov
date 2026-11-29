import argparse
import sys
from pathlib import Path

# Add src/reasoning to sys.path so the solver module can be imported from the repo root.
ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR / "src" / "reasoning"))

from CSP_integrated_with_contraints import (
    CSP,
    backtracking,
    build_csp_inputs,
    load_events,
    load_venues,
)


def main() -> None:
    # Accept the scenario name as a positional argument pointing to data/scenarios/(scenario).
    parser = argparse.ArgumentParser(description="Run event scheduling CSP solver.")
    parser.add_argument("scenario", help="Scenario folder under data/scenarios/")
    args = parser.parse_args()

    # Resolve the target scenario dataset directory directly.
    dataset_dir = ROOT_DIR / "data" / "scenarios" / args.scenario

    # Load inputs, build the CSP problem, and solve for the best schedule and unused seat score.
    events = load_events(dataset_dir / "events.json")
    venues = load_venues(dataset_dir / "venues.json")
    variables, domains, constraint, event_attendance, venue_capacity = build_csp_inputs(
        events, venues
    )

    csp = CSP(variables, domains, constraint)
    solution, score = backtracking(csp, {}, domains, event_attendance, venue_capacity)

    # Print the schedule summary or report when no valid assignment is possible.
    print(f"Dataset: {dataset_dir}")
    if solution is None:
        print("Result: No valid schedule found.")
        return

    print("Assigned Schedule:")
    for event_id, assignment in solution.items():
        print(f"  - {event_id} -> {assignment}")

    print(f"Unused seat score: {score}")


if __name__ == "__main__":
    main()