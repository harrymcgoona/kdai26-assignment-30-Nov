# kdai26-assignment-30-Nov

## Data

The knowledge base reads two JSON files in `data/`:

- `venues.json`: 8 rooms, each with a capacity, features (`projector`, `computers`, `exam_desks`, and so on) and the time slots it is free (`Mon-09:00` format)
- `events.json`: 10 events, each with a type, the number of attendees, the organiser and the class group

The rules in `knowledge_base.py` work out what room features each event needs from its type and size.

`data/scenarios/` has extra test cases:

| Scenario | What it shows |
| :--- | :--- |
| `original_5_events` | the first small dataset (best score 220) |
| `organiser_clash` | same lecturer, one time slot, so no schedule is possible |
| `no_room_big_enough` | a 400-person event is caught by the data checks before the search runs |
| `large_13_events` | a bigger problem used to look at search time |

### Data checks

`src/input/data_validation.py` checks the files before they are loaded: missing fields, bad numbers, badly written slots, duplicate ids, unknown event types and events that no room can hold. If something is wrong it lists every problem at once.

```powershell
.\.venv\Scripts\python.exe -m src.input.data_validation
