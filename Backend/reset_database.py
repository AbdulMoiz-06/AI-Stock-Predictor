#!/usr/bin/env python3
"""
DATABASE RESET & INITIALIZATION SCRIPT
Run this first to set up a clean database for the demo
"""

import sys
import os
import sqlite3
from pathlib import Path

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def reset_database():
    """Reset the database to clean state"""
    
    # Find database file
    db_path = Path("stock_predictions.db")
    
    print("[*] Resetting database...")
    
    # Remove old database if exists
    if db_path.exists():
        try:
            db_path.unlink()
            print("[+] Old database removed")
        except PermissionError as pe:
            print("[-] Could not remove old database (it may be in use).")
            print("    Make sure any running server/processes are stopped and try again.")
            print(f"    Details: {pe}")
            return False

    # Recreate with proper schema
    from database.connection import init_db
    
    print("[*] Creating new database with updated schema...")
    init_db()
    print("[+] Database initialized successfully")
    
    # Verify tables exist
    conn = sqlite3.connect("stock_predictions.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print("\n[Database Tables Created:]")
    for table in tables:
        print(f"  - {table[0]}")
    
    conn.close()
    print("\n[+] Database is ready for the demo!")
    return True

if __name__ == "__main__":
    print("\n" + "="*70)
    print("DATABASE INITIALIZATION".center(70))
    print("="*70 + "\n")
    
    try:
        reset_database()
    except Exception as e:
        print(f"\n[-] Error: {e}")
        sys.exit(1)
