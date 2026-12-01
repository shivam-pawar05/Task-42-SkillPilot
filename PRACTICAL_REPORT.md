# Practical: Implement a Primary–Standby Switchover Test

## Aim
To perform a primary–standby switchover test and document the steps and results.

## Objectives
- Verify synchronization between the primary and standby databases.
- Perform a manual switchover.
- Confirm that the application can connect to the new primary.
- Restore the original primary–standby configuration.

## Software Requirements
- Windows, Linux, or macOS
- Python 3.9+
- SQLite (included with Python)

## Theory
A primary–standby arrangement keeps a secondary database copy synchronized
with the primary. During a planned switchover, the standby is promoted to become
the active database. The application is then directed to the new primary.
After testing, the original arrangement can be restored.

This practical uses two local SQLite files to demonstrate the sequence. It
simulates the role change and data synchronization; it does not configure
actual database-server replication.

## Procedure

### 1. Verify synchronization between primary and standby
Run `python switchover.py sync`, followed by
`python switchover.py verify`. The program compares the rows in both databases.

### 2. Execute a manual switchover command
Run `python switchover.py switchover`. The program checks that the databases
match, then updates the active-database setting to `STANDBY`.

### 3. Confirm application connectivity to the new primary
Run `python switchover.py app-check`. The application test reads from and writes
to the database currently selected as active. The output identifies the
database used.

### 4. Re-establish the original configuration
Run `python switchover.py restore`. The current active database is copied back
to the original primary and the active setting is changed to `PRIMARY`.

## Expected Results
- Synchronization verification reports `PASS`.
- Manual switchover changes the active database to `STANDBY`.
- Application connectivity test reports `PASS` and identifies `STANDBY`.
- Restore changes the active database back to `PRIMARY`.

## Result
The primary–standby switchover workflow was demonstrated successfully in a
local SQLite learning simulation.

## Conclusion
The practical demonstrates synchronization checking, manual role switching,
application connectivity verification, and restoration of the original
configuration. Real production systems require database-specific replication,
monitoring, fencing, backup, and failover procedures.
