from contextlib import closing
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent / "sales.db"

with closing(sqlite3.connect(DB_PATH)) as conn:
    conn.executescript(
        """
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            segment TEXT NOT NULL
        );

        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            product TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            order_date TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        );
        """
    )

    customers = [
        (1, "Northstar Logistics", "Mumbai", "Enterprise"),
        (2, "Cedar Health Clinic", "Pune", "SMB"),
        (3, "Brightline SaaS", "Bengaluru", "Mid-Market"),
        (4, "Metro Retail Co", "Delhi", "Enterprise"),
        (5, "Kaveri Foods", "Chennai", "SMB"),
    ]
    orders = [
        (101, 1, "API Connector Setup", 1200.0, "paid", "2026-10-14"),
        (102, 1, "Monthly Support", 350.0, "paid", "2026-11-14"),
        (103, 2, "Analytics Dashboard", 850.0, "paid", "2026-10-22"),
        (104, 3, "Workflow Automation", 1500.0, "paid", "2026-11-03"),
        (105, 3, "Extra Seat Pack", 250.0, "pending", "2026-12-10"),
        (106, 4, "ERP Integration", 2400.0, "paid", "2026-11-19"),
        (107, 4, "Training Workshop", 600.0, "refunded", "2026-11-28"),
        (108, 5, "Starter Site", 450.0, "paid", "2026-12-02"),
        (109, 2, "Data Cleanup", 300.0, "pending", "2026-12-15"),
        (110, 1, "Monthly Support", 350.0, "paid", "2026-12-14"),
    ]

    conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", customers)
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", orders)
    conn.commit()

print(f"Created sample database at {DB_PATH}")
