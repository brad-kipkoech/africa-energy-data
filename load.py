from pymongo import MongoClient
import pandas as pd
import json
import os
import datetime
from dotenv import load_dotenv

load_dotenv()

df = pd.read_csv("cleaned.csv")

def transform_row(row):

    year_cols = [col for col in df.columns if col.isdigit()]
    data_points = {year: row[year] for year in year_cols if not pd.isna(row[year])}

    id_str = f"{row['country'].lower()}_{row['country_serial']}_{row['sector'].lower()}_{row['sub_sector'].lower()}_{row['sub_sub_sector'].lower()}_{row['metric'].lower().replace(' ', '_')}_{row['unit'].lower()}"

    sample_val = next(iter(data_points.values()), None)
    if isinstance(sample_val, (int, float)):
        data_type = "float"
    elif isinstance(sample_val, str):
        data_type = "string"
    else:
        data_type = "unknown"

    doc = {
        "id": id_str,
        "country": row["country"],
        "data_points": data_points,
        "data_type": data_type,
        "data_year_count": len(data_points),
        "data_years": list(data_points.keys()),
        "description": None,
        "metadata": {
            "created_at": datetime.datetime.utcnow().isoformat() + "Z",
            "last_updated": datetime.datetime.utcnow().isoformat() + "Z",
            "source_file": "cleaned.csv",
            "notes": None,
            "data_version": "1.0",
            "has_recent_data": True,
            "is_estimated": False,
            "source_collection": "Africa Energy Data"
        },
        "metric": row["metric"],
        "sector": row["sector"],
        "serial": int(row["country_serial"]),
        "source_link": row["source_link"],
        "sources": row["source"],
        "sub_sector": row["sub_sector"],
        "sub_sub_sector": row["sub_sub_sector"],
        "tags": [
            row["sub_sector"].lower(),
            row["metric"].lower(),
            row["sector"].lower()
        ],
        "unit": row["unit"],
        "validated": False
    }

    return doc

records = df.apply(transform_row, axis=1).to_list()

with open("formatted_africa_energy.json", "w") as f:
    json.dump(records, f, indent=2)


MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["energy_db"]
collection = db["africa_energy"]

collection.insert_many(records)

print(f"Inserted {len(records)} formatted records into MongoDB Atlas!")
