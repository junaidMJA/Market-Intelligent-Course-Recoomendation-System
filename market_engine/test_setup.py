import pandas as pd
import os
import sys

def test_imports():
    try:
        import fastapi
        import sqlalchemy
        import pandas
        import openai
        print("✅ Core imports successful.")
    except ImportError as e:
        print(f"❌ Import failed: {e}")

def test_csv_access():
    files = [
        "c:/Recoomendation System/skills.csv",
        "c:/Recoomendation System/Pakistan Available Job Dec 19 - Mar-21.csv"
    ]
    for f in files:
        if os.path.exists(f):
            print(f"✅ Found: {f}")
            try:
                df = pd.read_csv(f, nrows=5)
                print(f"   Successfully read first 5 rows of {os.path.basename(f)}")
            except Exception as e:
                print(f"   ❌ Error reading {f}: {e}")
        else:
            print(f"❌ Not found: {f}")

if __name__ == "__main__":
    print("--- Market Engine Setup Test ---")
    test_imports()
    test_csv_access()
    print("--------------------------------")
