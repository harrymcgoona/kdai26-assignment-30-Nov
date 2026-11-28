# small helpers shared by the test files
from pathlib import Path

from src.input.data_validation import load_data
from src.knowledge.constraints import build_csp_inputs
from src.reasoning.CSP_integrated_with_contraints import CSP, backtracking

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SCENARIOS = DATA_DIR / "scenarios"


def solve(folder):
    # load a data folder and run henrys solver on it
    # gives back everything a test might want to look at
    events, venues = load_data(folder)
    variables, domains, constraint, attendance, capacity = build_csp_inputs(events, venues)
    problem = CSP(variables, domains, constraint)
    solution, score = backtracking(problem, {}, domains, attendance, capacity)
    return events, venues, problem, domains, solution, score
