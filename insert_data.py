import sqlite3
from pathlib import Path

conn = sqlite3.connect(Path(__file__).parent / "college.db")
cursor = conn.cursor()

# Remove old sample timetable
cursor.execute("DELETE FROM timetable WHERE semester = 4")
cursor.execute("DELETE FROM timetable WHERE semester = 5")

# Faculty details
faculty = {
    "TOC": "Prof. Vijaylaxmi N.",
    "SE": "Prof. Swarupa",
    "CN": "Prof. Manorma Patil",
    "AI": "Prof. Vinaya / Prof. Kusum",
    "RM": "Prof. Ruthika K. / Prof. Laxmi",
    "ES": "Prof. Sandhya",
    "WEB LAB": "Prof. Kavya",
    "MINI PROJECT": "Prof. Swarupa / Prof. Kusum",
    "AI TUTORIAL": "Prof. Vinaya / Prof. Kusum",
    "TOC TUTORIAL": "Prof. Vijaylaxmi N.",
    "CN LAB": "Not specified",
    "SD": "Not specified",
    "Departmental Activity": "Not specified"
}

# Actual Semester 5 Section B timetable
schedule = [

    # Monday
    ("Monday", "TOC", "9:15 - 10:15 AM", "211"),
    ("Monday", "SD", "10:15 - 11:15 AM", "211"),
    ("Monday", "RM", "11:30 AM - 12:30 PM", "211"),
    ("Monday", "SE", "12:30 - 1:30 PM", "211"),
    ("Monday", "AI TUTORIAL", "2:15 - 3:15 PM", "211"),
    ("Monday", "TOC TUTORIAL", "3:15 - 4:15 PM", "211"),

    # Tuesday
    ("Tuesday", "TOC", "9:15 - 10:15 AM", "211"),
    ("Tuesday", "SD", "10:15 - 11:15 AM", "211"),
    ("Tuesday", "RM", "11:30 AM - 12:30 PM", "211"),
    ("Tuesday", "CN", "12:30 - 1:30 PM", "211"),
    ("Tuesday", "MINI PROJECT", "2:15 - 4:15 PM", "201"),

    # Wednesday
    ("Wednesday", "AI", "9:15 - 10:15 AM", "211"),
    ("Wednesday", "SD", "10:15 - 11:15 AM", "211"),
    ("Wednesday", "WEB LAB", "11:30 AM - 1:30 PM", "201"),
    ("Wednesday", "CN", "2:15 - 3:15 PM", "211"),
    ("Wednesday", "RM", "3:15 - 4:15 PM", "211"),

    # Thursday
    ("Thursday", "CN", "9:15 - 10:15 AM", "211"),
    ("Thursday", "SD", "10:15 - 11:15 AM", "211"),
    ("Thursday", "MINI PROJECT", "11:30 AM - 1:30 PM", "201"),
    ("Thursday", "SE", "2:15 - 3:15 PM", "211"),
    ("Thursday", "AI", "3:15 - 4:15 PM", "211"),

    # Friday
    ("Friday", "CN LAB", "9:15 - 11:15 AM", "301"),
    ("Friday", "SE", "11:30 AM - 12:30 PM", "211"),
    ("Friday", "AI", "12:30 - 1:30 PM", "211"),
    ("Friday", "ES", "2:15 - 3:15 PM", "211"),
    ("Friday", "TOC", "3:15 - 4:15 PM", "211"),

    # Saturday
    ("Saturday", "RM", "9:15 - 10:15 AM", "211"),
    ("Saturday", "SE", "10:15 - 11:15 AM", "211"),
    ("Saturday", "CN", "11:30 AM - 12:30 PM", "211"),
    ("Saturday", "TOC", "12:30 - 1:30 PM", "211"),
    ("Saturday", "Departmental Activity", "2:15 - 4:15 PM", "309")
]

for day, subject, time, room in schedule:

    cursor.execute("""
        INSERT INTO timetable
        (semester, day, subject, teacher, time, classroom)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (5, day, subject, faculty[subject], time, room))

# Create separate faculty table
cursor.execute("""
CREATE TABLE IF NOT EXISTS faculty (
    subject_code TEXT PRIMARY KEY,
    subject TEXT,
    teacher TEXT
)
""")

faculty_data = [
    ("BCS501", "SE", "Prof. Swarupa"),
    ("BCS502", "CN", "Prof. Manorma Patil"),
    ("BCS503", "TOC", "Prof. Vijaylaxmi N."),
    ("BCSL504", "WEB LAB", "Prof. Kavya"),
    ("BCS515B", "AI", "Prof. Vinaya / Prof. Kusum"),
    ("BCS586", "MINI PROJECT", "Prof. Swarupa / Prof. Kusum"),
    ("BRMK557", "RM", "Prof. Ruthika K. / Prof. Laxmi"),
    ("BCS508", "ES", "Prof. Sandhya"),
    ("NNSK559/BPEK559/BYOK559", "PE/NSS/YOGA", "Prof. Ruthika K.")
]

cursor.executemany("""
INSERT OR REPLACE INTO faculty
VALUES (?, ?, ?)
""", faculty_data)

conn.commit()
conn.close()

print("Actual Semester 5 B timetable added successfully!")
print("Faculty details added successfully!")