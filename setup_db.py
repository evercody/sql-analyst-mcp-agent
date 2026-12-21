import sqlite3

conn = sqlite3.connect("utility_grid.db")
cur = conn.cursor()

# 1. Create two realistic relational tables
cur.executescript("""
DROP TABLE IF EXISTS meter_telemetry;
DROP TABLE IF EXISTS substations;

CREATE TABLE substations (
    substation_id TEXT PRIMARY KEY,
    substation_name TEXT NOT NULL,
    region TEXT NOT NULL,
    field_lead TEXT NOT NULL
);

CREATE TABLE meter_telemetry (
    reading_id INTEGER PRIMARY KEY AUTOINCREMENT,
    substation_id TEXT NOT NULL,
    reading_date TEXT NOT NULL,
    avg_voltage_kv REAL NOT NULL,
    load_mw REAL NOT NULL,
    status_flag TEXT NOT NULL,
    FOREIGN KEY (substation_id) REFERENCES substations(substation_id)
);
""")

# 2. Seed substations (using local Saskatchewan-inspired names)
substations = [
    ("SUB-01", "Wascana North", "Regina", "Sarah Jenkins"),
    ("SUB-02", "Qu'Appelle Valley", "Central", "Marcus Vance"),
    ("SUB-03", "Prairie South", "Moose Jaw", "Elena Rostova"),
]
cur.executemany("INSERT INTO substations VALUES (?, ?, ?, ?);", substations)

# 3. Seed telemetry rows (with planted voltage drops & anomalies on SUB-02)
telemetry = [
    ("SUB-01", "2026-12-18", 138.2, 42.5, "NORMAL"),
    ("SUB-01", "2026-12-19", 137.9, 44.1, "NORMAL"),
    ("SUB-01", "2026-12-20", 138.0, 43.8, "NORMAL"),
    ("SUB-02", "2026-12-18", 137.5, 51.0, "NORMAL"),
    ("SUB-02", "2026-12-19", 119.4, 68.9, "VOLTAGE_DROP"),
    ("SUB-02", "2026-12-20", 118.1, 71.2, "VOLTAGE_DROP"),
    ("SUB-03", "2026-12-18", 138.4, 31.2, "NORMAL"),
    ("SUB-03", "2026-12-19", 138.1, 30.8, "NORMAL"),
    ("SUB-03", "2026-12-20", 129.0, 49.5, "VOLTAGE_DROP"),
]
cur.executemany(
    "INSERT INTO meter_telemetry (substation_id, reading_date, avg_voltage_kv, load_mw, status_flag) VALUES (?, ?, ?, ?, ?);",
    telemetry,
)

conn.commit()
conn.close()
print("Created utility_grid.db with 'substations' and 'meter_telemetry' tables.")
