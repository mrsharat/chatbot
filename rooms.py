import re

rooms = {}

# Automatically create 33 rooms

floor_names = {
    1: "First Floor",
    2: "Second Floor",
    3: "Third Floor"
}

for floor in range(1, 4):

    for number in range(1, 12):

        room_number = str(floor * 100 + number)

        rooms[room_number] = {
            "name": "Room " + room_number,
            "floor": floor_names[floor],
            "floor_number": floor
        }


# Assign known classroom and laboratory names

rooms["201"]["name"] = "Web Lab and Mini Project"

rooms["211"]["name"] = "Semester 5 B Classroom"

rooms["301"]["name"] = "Computer Networks Lab"

rooms["309"]["name"] = "Departmental Activity"


# Display individual room details

def room_details(number):

    room = rooms[number]

    return (
        f"Room Number: {number}\n"
        f"Room Name: {room['name']}\n"
        f"Floor: {room['floor']}\n"
        f"Floor Number: {room['floor_number']}"
    )


def get_rooms(message):

    message = message.lower()

    # Search by room number

    number = re.search(r"\b\d{3}\b", message)

    if number:

        room_number = number.group()

        if room_number in rooms:
            return room_details(room_number)

        return "Room information is not available."


    # Search by floor number

    floors = {
        "first floor": 1,
        "1st floor": 1,
        "floor 1": 1,

        "second floor": 2,
        "2nd floor": 2,
        "floor 2": 2,

        "third floor": 3,
        "3rd floor": 3,
        "floor 3": 3
    }

    for floor, floor_number in floors.items():

        if floor in message:

            reply = floor_names[floor_number] + "\n\n"

            for number, room in rooms.items():

                if room["floor_number"] == floor_number:

                    reply += (
                        f"{number} - {room['name']}\n"
                    )

            reply += "\nTotal Rooms: 11"

            return reply


    # Search by room name

    aliases = {
        "cn lab": "301",
        "computer networks lab": "301",
        "web lab": "201",
        "web technology lab": "201",
        "mini project": "201",
        "my classroom": "211",
        "my room": "211",
        "departmental activity": "309"
    }

    for name, number in aliases.items():

        if name in message:

            return room_details(number)


    # Display all floors and rooms

    reply = "College Floors and Rooms Directory\n\n"

    reply += "Total Floors: 3\n"
    reply += "Total Rooms: 33\n\n"

    for floor_number in range(1, 4):

        reply += floor_names[floor_number] + "\n"

        for number, room in rooms.items():

            if room["floor_number"] == floor_number:

                reply += (
                    f"{number} - {room['name']}\n"
                )

        reply += "\n"

    return reply