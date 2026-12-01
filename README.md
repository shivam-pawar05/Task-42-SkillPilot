# Primary–Standby Database Switchover Test (Learning Project)

This project is a **local educational simulation** of a primary–standby database
switchover. It demonstrates the four tasks in the supplied screenshot:

1. Verify synchronization between primary and standby.
2. Execute a manual switchover.
3. Confirm application connectivity to the new primary.
4. Re-establish the original configuration.

> Important: This is a safe classroom simulation using two local SQLite database
> files. It is not PostgreSQL/MySQL replication and must not be used as a
> production high-availability or disaster-recovery system.

## Requirements
- Python 3.9 or newer
- No third-party packages required

## Run
Open a terminal in this folder and run:

```bash
python switchover.py init
python switchover.py demo
```

You can also run each step separately:

```bash
python switchover.py status
python switchover.py sync
python switchover.py verify
python switchover.py switchover
python switchover.py app-check
python switchover.py restore
python switchover.py status
```

On Windows, use `py` instead of `python` if that is how Python is installed.

## Project structure

```text
primary_standby_switchover_project/
├── switchover.py
├── README.md
├── PRACTICAL_REPORT.md
├── requirements.txt
└── data/
    └── (created automatically by init)
```

## What each command does
- `init`: creates two SQLite database files with the same starter data and sets
  `PRIMARY` as the active database.
- `sync`: copies the primary database contents to the standby database.
- `verify`: compares the records and reports whether both databases match.
- `switchover`: changes the active database pointer from the current primary
  to the standby database after checking synchronization.
- `app-check`: runs a small application-style read/write check against the
  currently active database.
- `restore`: synchronizes the original primary from the current active database
  and switches the active pointer back to the original primary.
- `demo`: performs the complete sequence and prints the results.

The script creates its database files inside `data/`. Delete that folder and run
`init` again to reset the demonstration.
