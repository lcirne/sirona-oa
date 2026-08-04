# Sirona Imaging Case Queue API

A Django REST Framework API for managing an imaging-case queue. Cases move from
`PENDING`, to `IN_PROGRESS` when claimed, and to `COMPLETED` when a report is
submitted.

## Requirements

- Python 3.12 or later
- `pip`

## Setup

Create a virtual environment and install dependencies.

### macOS or Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the application

The startup script applies outstanding migrations, adds missing seed data, and
starts the development server at `http://127.0.0.1:8000/`.

### macOS or Linux

```bash
./run.sh
```

### Windows (PowerShell)

I developed this project on macOS so I didn't create a similar
run script for windows as I wouldn't be able to test its functionality.
For running on windows use the following PowerShell commands:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_cases
.\.venv\Scripts\python.exe manage.py runserver
```

## Run tests

### macOS or Linux

```bash
.venv/bin/python manage.py test cases
```

### Windows (PowerShell)

```powershell
.\.venv\Scripts\python.exe manage.py test cases
```


## Design decision

When deciding how to design the functionality of the transition of cases between states I had come up with two possible options. The first was handling all transitions of case states in the views or functions that correspond to each state change. This was a viable option since only one function corresponded to each state change. The other option was to handle all state transitions in the Case model itself, effectively splitting up the logic by creating a reusable function in the Case class to be imported into views. 

I chose to go with the second option primarily because it made the code more scalable. If I eventually need to create other views that handle the same state transitions, I already have a function I can call instead of rewriting the same code down the line (or making the same change). It also allows me to keep all HTTP oriented logic - request validation and response codes - in `views.py` file and all queue rules in `models.py`.

## Assumptions

**Q**: Should API field names follow the assignment's camelCase examples or
Django's snake_case model convention?
**A**: Return and accept the camelCase api names in JSON but map them internally to snake case model fields for consistency in the codebase.

**Q**: Should reports consisting of only whitespace be considered empty?
**A**: Yes, surrounding whitespace is trimmed and a report containing no remaining characters is rejected.

**Q**: Which status code should an invalid state transition return? 
**A**: 409 Conflict, because the request is syntactically valid but conflicts with the case’s current state.

**Q**: What should GET /cases do when status is not one of the supported queue states?
**A**: Return 400 Bad Request with a validation error. An omitted or empty status is treated as no filter.

**Q**: If a report request has both an invalid case state and an invalid report body, which error should be returned?
**A**: Return 400 Bad Request for the malformed report first, because request-body validation occurs before the model transition is attempted.

**Q**: Should unclaiming also clear claimedAt?
**A**: Yes. Returning a case to PENDING removes its active claim, so its claim timestamp should be null.
