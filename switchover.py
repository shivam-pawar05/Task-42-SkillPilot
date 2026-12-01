#!/usr/bin/env python3
"""Educational primary/standby switchover simulation using SQLite."""

from __future__ import annotations

import argparse
import shutil
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PRIMARY_DB = DATA / "primary.db"
STANDBY_DB = DATA / "standby.db"
ACTIVE_FILE = DATA / "active_database.txt"
ORIGINAL_PRIMARY = "PRIMARY"
ROLES = {"PRIMARY": PRIMARY_DB, "STANDBY": STANDBY_DB}


def connect(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(path)


def create_database(path: Path) -> None:
    with connect(path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY,
                customer_name TEXT NOT NULL,
                city TEXT NOT NULL
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO customers(customer_id, customer_name, city) VALUES (?, ?, ?)",
                [
                    (1, "Aarav Sharma", "Pune"),
                    (2, "Mira Patil", "Mumbai"),
                    (3, "Kabir Deshmukh", "Nashik"),
                ],
            )
        conn.execute("""
            CREATE TABLE IF NOT EXISTS app_test_log (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL
            )
        """)


def init() -> None:
    DATA.mkdir(exist_ok=True)
    for path in (PRIMARY_DB, STANDBY_DB):
        create_database(path)
    shutil.copy2(PRIMARY_DB, STANDBY_DB)
    ACTIVE_FILE.write_text("PRIMARY\n", encoding="utf-8")
    print("[PASS] Primary and standby databases initialized.")
    print("[INFO] Active database: PRIMARY")


def ensure_initialized() -> None:
    if not PRIMARY_DB.exists() or not STANDBY_DB.exists() or not ACTIVE_FILE.exists():
        raise RuntimeError("Project is not initialized. Run: python switchover.py init")


def active_role() -> str:
    ensure_initialized()
    role = ACTIVE_FILE.read_text(encoding="utf-8").strip().upper()
    if role not in ROLES:
        raise RuntimeError("Invalid active database setting. Run init to reset.")
    return role


def row_snapshot(path: Path) -> list[tuple]:
    with connect(path) as conn:
        return conn.execute(
            "SELECT customer_id, customer_name, city FROM customers ORDER BY customer_id"
        ).fetchall()


def sync() -> None:
    ensure_initialized()
    current = active_role()
    source = ROLES[current]
    target_role = "STANDBY" if current == "PRIMARY" else "PRIMARY"
    target = ROLES[target_role]
    shutil.copy2(source, target)
    print(f"[PASS] Synchronized {target_role} from active {current}.")


def verify() -> bool:
    ensure_initialized()
    primary_rows = row_snapshot(PRIMARY_DB)
    standby_rows = row_snapshot(STANDBY_DB)
    matched = primary_rows == standby_rows
    print(f"[INFO] Primary records: {len(primary_rows)}")
    print(f"[INFO] Standby records: {len(standby_rows)}")
    print("[PASS] Primary and standby are synchronized." if matched
          else "[FAIL] Primary and standby data do not match.")
    return matched


def switchover() -> None:
    ensure_initialized()
    current = active_role()
    target = "STANDBY" if current == "PRIMARY" else "PRIMARY"
    if not verify():
        raise RuntimeError("Switchover blocked: databases are not synchronized. Run sync first.")
    ACTIVE_FILE.write_text(target + "\n", encoding="utf-8")
    print(f"[PASS] Manual switchover completed: {target} is now active.")


def app_check() -> None:
    role = active_role()
    db_path = ROLES[role]
    try:
        with connect(db_path) as conn:
            count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
            conn.execute(
                "INSERT INTO app_test_log(message) VALUES (?)",
                (f"Application connectivity check succeeded on {role}",),
            )
        print(f"[PASS] Application connected to {role}.")
        print(f"[INFO] Customer records available: {count}")
    except sqlite3.Error as exc:
        print(f"[FAIL] Application connectivity check failed: {exc}")
        raise


def restore() -> None:
    ensure_initialized()
    current = active_role()
    if current == ORIGINAL_PRIMARY:
        print("[INFO] PRIMARY is already active; original configuration is in place.")
        return
    shutil.copy2(ROLES[current], PRIMARY_DB)
    ACTIVE_FILE.write_text("PRIMARY\n", encoding="utf-8")
    print("[PASS] Original configuration restored: PRIMARY is active.")
    print("[PASS] Original PRIMARY synchronized from the active database.")


def status() -> None:
    role = active_role()
    print(f"Active database: {role}")
    print(f"Primary database file exists: {PRIMARY_DB.exists()}")
    print(f"Standby database file exists: {STANDBY_DB.exists()}")


def demo() -> None:
    print("\n=== PRIMARY–STANDBY SWITCHOVER TEST ===")
    print("\nStep 1: Synchronization")
    sync()
    verify()
    print("\nStep 2: Manual switchover")
    switchover()
    print("\nStep 3: Application connectivity")
    app_check()
    print("\nStep 4: Restore original configuration")
    restore()
    print("\nFinal status:")
    status()
    print("\n=== DEMONSTRATION COMPLETED ===")


def main() -> int:
    parser = argparse.ArgumentParser(description="Primary–standby switchover learning simulation")
    parser.add_argument(
        "command",
        choices=["init", "sync", "verify", "switchover", "app-check", "restore", "status", "demo"],
        help="operation to perform",
    )
    args = parser.parse_args()
    actions = {
        "init": init,
        "sync": sync,
        "verify": verify,
        "switchover": switchover,
        "app-check": app_check,
        "restore": restore,
        "status": status,
        "demo": demo,
    }
    try:
        actions[args.command]()
        return 0
    except (RuntimeError, sqlite3.Error, OSError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
