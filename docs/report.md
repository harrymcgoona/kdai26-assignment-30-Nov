# Technical Report: CSP Event Scheduling Solver

## 1. Problem Formulation & Knowledge Representation

### Knowledge Base & Forward Chaining
Rather than hardcoding room requirements onto every event in `events.json`, `knowledge_base.py` applies forward-chaining rules to infer required venue features (such as `projector`, `computers`, or `exam_desks`) from each event's type and attendee count. Pre-search validation (`src/input/data_validation.py`) verifies schema integrity, slot syntax (`Mon-09:00`), unique IDs, and static feasibility before domain construction begins—reporting all input errors in a single pass.

### CSP Definition
- **Variables:** Events requiring room and timeslot assignments.
- **Domains:** Compatible `(room, timeslot)` pairs built from `venues.json` availability and inferred event requirements.
- **Hard Constraints:**
  - **Capacity:** Venue capacity must meet or exceed event attendance.
  - **Features:** Venue must satisfy all inferred equipment and layout requirements.
  - **Room Exclusivity:** At most one event may occupy a room in any given timeslot.
  - **Organiser & Group Clashes:** No lecturer/organiser or student class group may be assigned to two events in the same timeslot.
- **Soft Objective:** Maximize schedule quality by minimizing unused seat capacity across assigned venues.

---

## 2. System Architecture & Search Strategy

### Pipeline Overview
`Input data (Events & venues)` → `Knowledge base & constraints (Data loading, domains, rules)` → `Core reasoning & search (CSP, MRV, backtracking, forward checking)` → `Evaluation & output (Allocation, scoring, best schedule)`

### Search & Heuristics
- **Backtracking with Minimum Remaining Values (MRV):** At each branching step, the solver selects the unassigned event with the smallest remaining legal domain. Tightly constrained events are assigned first, surfacing dead ends near the top of the search tree.
- **Forward Checking:** Whenever an event is assigned a `(room, timeslot)` pair, conflicting values are immediately pruned from the domains of unassigned events that share the same room, organiser, or class group.
- **Solution Evaluation:** Complete valid assignments are scored according to seat-fit efficiency, retaining the highest-scoring schedule discovered during search.

---

## 3. Experimental Evaluation

| Scenario | Events / Venues | Result | Solver & Validation Behavior |
| :--- | :--- | :--- | :--- |
| `original_5_events` | 5 events | Valid schedule (best score: `220`) | Small domain space allows rapid search and optimal seat-fit selection. |
| `organiser_clash` | Clash case | No valid schedule found | Forward checking and clash constraints exhaust branches cleanly when one organiser is forced into a single slot. |
| `no_room_big_enough` | Includes 400-person event | Rejected prior to search | Pre-search validation flags insufficient room capacity immediately without invoking backtracking. |
| `large_13_events` | 13 events | Valid schedule found | Demonstrates runtime scaling as branching depth and optimization comparisons increase across larger event sets. |

### Key Takeaways
- **Fail-Fast Validation:** Separating static input checks (`no_room_big_enough`) from search prevents wasted computation on structurally impossible datasets.
- **Constraint Propagation Impact:** Pairing MRV with forward checking resolves local conflicts (`organiser_clash`) without exploring full assignments.
- **Verification Independence:** The 45-test suite in `tests/` independently re-validates generated schedules against all hard constraints rather than relying solely on solver return flags (see `README.md` for execution details).

---

## 4. Limitations & Future Work

- **Exponential Worst-Case Scaling:** While `large_13_events` completes cleanly, exhaustive search for an optimal score grows exponentially as event count and constraint density increase.
- **Planned Enhancements:**
  - **Branch-and-Bound Pruning:** Track partial unused-seat penalties during search and abandon branches that cannot beat the best score found so far.
  - **Least Constraining Value (LCV):** Order candidate `(room, timeslot)` choices to eliminate the fewest options for neighboring unassigned events.
  - **AC-3 Arc Consistency:** Strengthen pre-search domain reduction across pairwise constraints before branching begins.
