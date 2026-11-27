import sqlite3

conn = sqlite3.connect("college.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS timetable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    semester INTEGER,
    day TEXT,
    subject TEXT,
    teacher TEXT,
    time TEXT,
    classroom TEXT
)
""")

conn.commit()
conn.close()

print("Database created successfully!")
