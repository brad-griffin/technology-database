"""Shared paths and loaders for the 2026-11-27 full sanity check (read-only on the database)."""
import os
import pandas as pd
HOME = os.environ["HOME"]
CIMS = f"{HOME}/mnt/techdb-into-cims"
OUT = f"{CIMS}/data/processed_data/technology_database"
REC = f"{CIMS}/data/technology_database"
REF = f"{REC}/reference"
SRC = f"{CIMS}/src/CIMS/data_processing/technology_database"
TD = f"{HOME}/mnt/tech_data"
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 70)

def out(name, **kw):
    return pd.read_csv(f"{OUT}/{name}", low_memory=False, **kw)

def rec(name, **kw):
    return pd.read_csv(f"{REC}/{name}", low_memory=False, **kw)
