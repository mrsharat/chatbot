from flask import Flask, render_template, request, jsonify
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import re
from rooms import get_rooms

app = Flask(__name__)

DB_PATH = Path(__file__).parent / "college.db"

DAYS = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

SUBJECTS = {
    "TOC": ["toc", "theory of computation", "bcs503"],
    "SE": ["se", "software engineering", "bcs501"],
    "CN": ["cn", "computer networks", "bcs502"],
    "AI": ["ai", "artificial intelligence", "bcs515b"],
    "RM": ["rm", "research methodology", "ipr", "brmk557"],
    "ES": ["es", "environmental studies", "bcs508"],
    "WEB LAB": ["web lab", "web technology lab", "web tech lab", "bcsl504"],
    "CN LAB": ["cn lab", "computer networks lab"],
    "MINI PROJECT": ["mini project", "bcs586"],
    "AI TUTORIAL": ["ai tutorial"],
    "TOC TUTORIAL": ["toc tutorial"],
    "SD": ["sd", "skill development"],
    "Departmental Activity": ["departmental activity"],
    "PE/NSS/YOGA": ["pe", "nss", "yoga", "nnsk559", "bpek559", "byok559"]
}


def contains(message, word):

    return re.search(
        r"\b" + re.escape(word) + r"\b", message
    ) is not None


def get_subject(message):

    matches = []

    for subject, aliases in SUBJECTS.items():

        for alias in aliases:

            if contains(message, alias):

                matches.append((len(alias), subject))

    if matches:
        return max(matches)[1]

    return None


def get_time(value):

    start, end = value.split(" - ")

    if "AM" not in start and "PM" not in start:

        start += " " + end.split()[-1]

    start_time = datetime.strptime(
        start, "%I:%M %p"
    ).time()

    end_time = datetime.strptime(
        end, "%I:%M %p"
    ).time()

    return start_time, end_time


def format_records(records):

    if not records:
        return "No classes found."

    reply = ""

    for row in records:

        reply += (
            f"Day: {row['day']}\n"
            f"Subject: {row['subject']}\n"
            f"Teacher: {row['teacher']}\n"
            f"Time: {row['time']}\n"
            f"Room: {row['classroom']}\n\n"
        )

    return reply.strip()


def get_reply(message, conn):

    # Indian date and time

    now = datetime.now(ZoneInfo("Asia/Kolkata"))

    today = DAYS[now.weekday()]

    tomorrow = DAYS[
        (now + timedelta(days=1)).weekday()
    ]

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM timetable
        WHERE semester = 5
        ORDER BY id
    """)

    records = cursor.fetchall()

    cursor.execute("SELECT * FROM faculty")

    faculty = cursor.fetchall()

    subject = get_subject(message)

    day = None

    for d in DAYS:

        if contains(message, d.lower()):

            day = d
            break

    if "tomorrow" in message:

        day = tomorrow

    elif "today" in message:

        day = today

    # Rescheduling questions

    if any(word in message for word in [
        "reschedule",
        "cancelled",
        "canceled",
        "updated timetable",
        "conflict",
        "timetable changed"
    ]):

        return (
            "Live timetable changes are not connected yet. "
            "I can currently show the stored college timetable."
        )

    # College information

    if "principal" in message:

        return "Our Principal is Dr. S. V. Gorabal."

    if contains(message, "hod") or "head of department" in message:

        return "Our HOD is Dr. Pritam Dhumale."

    if "coordinator" in message:

        return "Timetable Coordinator: Manorma Patil."

    if "college name" in message or "which college" in message:

        return "Jain College of Engineering & Research."

    if "college located" in message or "college location" in message:

        return "Udyambag, Belagavi, Karnataka."

    if "university" in message or "affiliated" in message:

        return "Visvesvaraya Technological University (VTU), Belagavi."

    # Break timings

    if "lunch" in message and "after" not in message:

        return (
            "Lunch break: 1:30 PM to 2:15 PM.\n"
            "Duration: 45 minutes."
        )

    if "tea break" in message:

        return (
            "Tea break: 11:15 AM to 11:30 AM.\n"
            "Duration: 15 minutes."
        )

    # General class information

    if "college start" in message:

        return "According to the timetable, classes start at 9:15 AM."

    if "college end" in message or "classes finish" in message:

        return "The scheduled college day ends at 4:15 PM."

    if "my classroom" in message or "my room" in message:

        return "Semester 5 Section B classroom: Room 211."

    if "my semester" in message:

        return "Semester 5."

    if "my section" in message:

        return "Section B."

    # Laboratory batches

    if "lab batch" in message:

        return (
            "B1 Batch: USN 69 to 103.\n\n"
            "B2 Batch: USN 105 to 126, "
            "all diploma students, "
            "2JR23CS088 and 2JR23CS009."
        )

    # All professors

    if (
        "all professor" in message
        or "all teacher" in message
        or "faculty list" in message
    ):

        teachers = set()

        for row in faculty:

            for teacher in row["teacher"].split(" / "):

                teachers.add(teacher)

        return (
            "Faculty Members:\n\n"
            + "\n".join(sorted(teachers))
        )

    # All subjects and subject codes

    if (
        "all subject" in message
        or "semester subjects" in message
        or "subject codes" in message
    ):

        return "Semester 5 Subjects:\n\n" + "\n".join(
            f"{row['subject_code']} - {row['subject']}"
            for row in faculty
        )

    # Search professor by name

    teacher_matches = []

    for row in faculty:

        for teacher in row["teacher"].split(" / "):

            name = teacher.lower().replace("prof.", "").strip()

            if not name:
                continue

            first_name = name.split()[0]

            if contains(message, name) or contains(message, first_name):

                teacher_matches.append(row)

                break

    if teacher_matches:

        if "when" in message or "class timing" in message:

            matched_subjects = {
                row["subject"] for row in teacher_matches
            }

            selected = [
                row for row in records
                if row["subject"] in matched_subjects
                and (day is None or row["day"] == day)
            ]

            return format_records(selected)

        return "Faculty Details:\n\n" + "\n\n".join(
            f"Subject: {row['subject']}\n"
            f"Teacher: {row['teacher']}"
            for row in teacher_matches
        )

    # Next laboratory session

    if "next lab" in message:

        for offset in range(8):

            target_day = DAYS[
                (now.weekday() + offset) % 7
            ]

            for row in records:

                if row["day"] != target_day:
                    continue

                if "LAB" not in row["subject"]:
                    continue

                start, end = get_time(row["time"])

                if offset > 0 or start > now.time():

                    return (
                        "Next Laboratory Session:\n\n"
                        + format_records([row])
                    )

        return "No upcoming lab session found."

    # Today's next class

    if "next class" in message:

        for row in records:

            if row["day"] == today:

                start, end = get_time(row["time"])

                if start > now.time():

                    return (
                        "Next Class:\n\n"
                        + format_records([row])
                    )

        return "No more classes scheduled today."

    # Current class

    if "current class" in message or "class now" in message:

        for row in records:

            if row["day"] == today:

                start, end = get_time(row["time"])

                if start <= now.time() < end:

                    return (
                        "Current Class:\n\n"
                        + format_records([row])
                    )

        return "No class is scheduled right now."

    # Filter timetable

    selected = [
        row for row in records
        if (day is None or row["day"] == day)
        and (subject is None or row["subject"] == subject)
    ]

    # First and last classes

    if "first class" in message or "last class" in message:

        target = day or today

        classes = [
            row for row in selected
            if row["day"] == target
        ]

        if not classes:

            return "No classes scheduled for " + target

        if "first class" in message:

            return format_records([classes[0]])

        return format_records([classes[-1]])

    # Class ending time

    if "classes end" in message:

        target = day or today

        classes = [
            row for row in records
            if row["day"] == target
        ]

        if classes:

            end = get_time(classes[-1]["time"])[1]

            return (
                "Classes end at "
                + end.strftime("%I:%M %p")
            )

        return "No classes scheduled for " + target

    # Count classes

    if "how many" in message:

        if day or subject or "week" in message:

            return (
                f"Number of scheduled sessions: {len(selected)}"
            )

    # Classes after lunch

    if "after lunch" in message:

        target = day or today

        classes = [
            row for row in records
            if row["day"] == target
            and get_time(row["time"])[0].hour >= 14
        ]

        return format_records(classes)

    # Search subject code or teacher

    if subject:

        faculty_subject = subject

        if subject == "AI TUTORIAL":

            faculty_subject = "AI"

        elif subject == "TOC TUTORIAL":

            faculty_subject = "TOC"

        for row in faculty:

            if row["subject"] == faculty_subject:

                if "subject code" in message or "code of" in message:

                    return (
                        f"{subject} subject code: "
                        f"{row['subject_code']}"
                    )

                if (
                    "who" in message
                    or "teacher" in message
                    or "professor" in message
                    or "guide" in message
                ):

                    return (
                        f"{subject} Faculty: "
                        f"{row['teacher']}"
                    )

        return format_records(selected)

    # Day-wise timetable

    if day:

        if not selected:

            return f"No classes scheduled for {day}."

        return (
            day + " Timetable:\n\n"
            + format_records(selected)
        )

    # Greetings

    if any(
        contains(message, word)
        for word in ["hello", "hi", "hey"]
    ):

        return "Hello! Welcome to Smart Academic Assistant."

    if "thank" in message:

        return "You're welcome!"

    if contains(message, "bye"):

        return "Goodbye! Have a great day."

    # Help information

    if "help" in message or "timetable" in message:

        return (
            "I can help you with:\n\n"
            "1. Daily timetable\n"
            "2. Weekly timetable image\n"
            "3. Professor details\n"
            "4. Subject codes\n"
            "5. Classroom numbers\n"
            "6. Laboratory timings\n"
            "7. Lunch and tea breaks\n"
            "8. Current and next class\n"
            "9. College information\n"
            "10. College floors and rooms"
        )

    return (
        "Sorry, I don't understand your question.\n"
        "Try asking: Who teaches TOC?\n"
        "Or: Where is room 211?"
    )


# Home page

@app.route("/")
def home():

    return render_template("index.html")


# Chatbot API

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    message = data.get("message", "").lower().strip()

    message = re.sub(r"\s+", " ", message)

    message = message.replace("time table", "timetable")

    # Floors and Rooms

    if (
        "floor" in message
        or re.search(r"\broom\s*\d{3}\b", message)
        or "all rooms" in message
        or "room directory" in message
        or "my room" in message
        or "my classroom" in message
        or (
            "where" in message
            and any(word in message for word in [
                "lab",
                "mini project",
                "departmental activity"
            ])
        )
    ):

        return jsonify({
            "reply": get_rooms(message)
        })

    # Weekly timetable image questions

    weekly_questions = [
        "weekly timetable",
        "full timetable",
        "complete timetable",
        "week timetable",
        "weekly schedule",
        "entire timetable",
        "timetable image",
        "timetable photo",
        "timetable for this week",
        "whole timetable",
        "all days timetable",
        "semester 5 timetable",
        "5th semester timetable",
        "timetable of this week"
    ]

    # Display timetable image

    if (
        any(q in message for q in weekly_questions)
        and not any(word in message for word in [
            "updated",
            "rescheduled",
            "changed",
            "cancelled",
            "conflict",
            "how many"
        ])
    ):

        image_path = (
            Path(__file__).parent
            / "static"
            / "timetable.png"
        )

        if not image_path.exists():

            return jsonify({
                "reply": "Timetable image is missing from the static folder."
            })

        return jsonify({
            "reply": "Here is your Semester 5 (B) weekly timetable. Click the image to view it in full size.",
            "image": "/static/timetable.png"
        })

    # Retrieve information from database

    try:

        with sqlite3.connect(DB_PATH) as conn:

            conn.row_factory = sqlite3.Row

            reply = get_reply(message, conn)

        return jsonify({
            "reply": reply
        })

    except Exception as error:

        print(error)

        return jsonify({
            "reply": "Unable to retrieve information. Please try again."
        }), 500


# Run Flask application

if __name__ == "__main__":

    app.run(debug=True)