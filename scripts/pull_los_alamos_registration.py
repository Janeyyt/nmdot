"""Filter the 12GB FY25 vehicle registration pull to Los Alamos and White Rock.

Streams the .dta in 250K-row chunks (memory-safe), keeps city in
{LOS ALAMOS, WHITE ROCK}, and writes a CSV with address, vehicle-attribute,
and registration-timing fields.

Run from project root:
    python scripts/pull_los_alamos_registration.py
"""
from pathlib import Path
import pandas as pd

SRC = Path("/Volumes/Samsung SSD/FY25 Yuting pull.dta")
OUT = Path("data/los_alamos_registration.csv")
CHUNKSIZE = 250_000

KEEP_CITIES = {"LOS ALAMOS", "WHITE ROCK"}

KEY_COLS = ["vin", "client_seq_num"]
ADDRESS_COLS = ["address_type", "street_1", "street_2", "city", "state", "zip"]
VEHICLE_COLS = [
    "make", "model", "model_year", "body_type",
    "primary_color", "secondary_color", "fuel_type",
    "num_cyls", "num_doors", "num_passengers", "num_seats",
    "weight", "dgvw",
]
REG_TIMING_COLS = [
    "issue_date", "expiration_date", "previous_expiration_date",
    "emission_expiration", "nmi_bulk_date", "nmdot_added_date",
    "new_record", "first_registration_year", "reg_2yr_flag",
    "reg_status", "reg_type", "vehicle_class",
]
KEEP_COLS = KEY_COLS + ADDRESS_COLS + VEHICLE_COLS + REG_TIMING_COLS


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)

    total_in = 0
    total_kept = 0
    first_write = True

    with pd.read_stata(SRC, chunksize=CHUNKSIZE, convert_categoricals=False) as itr:
        for i, chunk in enumerate(itr, 1):
            total_in += len(chunk)
            mask = chunk["city"].astype(str).str.strip().str.upper().isin(KEEP_CITIES)
            kept = chunk.loc[mask, KEEP_COLS].copy()
            # Strip the trailing \r artifact on ZIP noted in the codebook
            kept["zip"] = kept["zip"].astype(str).str.rstrip("\r\n")
            total_kept += len(kept)
            kept.to_csv(OUT, mode="w" if first_write else "a",
                        header=first_write, index=False)
            first_write = False
            print(f"chunk {i:>3}: read {len(chunk):>7,}  kept {len(kept):>5,}  "
                  f"running total kept {total_kept:>6,}")

    print()
    print(f"Read    : {total_in:>10,} rows")
    print(f"Kept    : {total_kept:>10,} rows")
    print(f"Written : {OUT}")


if __name__ == "__main__":
    main()
