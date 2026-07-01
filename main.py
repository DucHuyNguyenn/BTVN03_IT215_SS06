from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]


class Room(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    capacity: int = Field(gt=0)
    status: Literal["AVAILABLE", "IN_USE", "MAINTENANCE"]


class RoomBooking(BaseModel):
    room_id: int
    class_name: str = Field(min_length=1)
    student_count: int = Field(gt=0)
    date: str
    slot: Literal["MORNING", "AFTERNOON", "EVENING"]


# =========================
# ROOM CRUD
# =========================

@app.post("/rooms", status_code=status.HTTP_201_CREATED)
def create_room(room: Room):
    for r in rooms:
        if r["code"] == room.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room code already exists"
            )

    new_room = {
        "id": max([r["id"] for r in rooms]) + 1 if rooms else 1,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status
    }

    rooms.append(new_room)

    return {
        "message": "Room created successfully",
        "room": new_room
    }


@app.get("/rooms")
def get_rooms(
    keyword: str | None = None,
    status: Literal["AVAILABLE", "IN_USE", "MAINTENANCE"] | None = None,
    min_capacity: int | None = None
):
    result = rooms

    if keyword:
        keyword = keyword.lower()
        result = list(filter(
            lambda r:
            keyword in r["code"].lower()
            or keyword in r["name"].lower(),
            result
        ))

    if status:
        result = list(filter(
            lambda r: r["status"] == status,
            result
        ))

    if min_capacity is not None:
        result = list(filter(
            lambda r: r["capacity"] >= min_capacity,
            result
        ))

    return {
        "total": len(result),
        "rooms": result
    }


@app.get("/rooms/{room_id}")
def get_room(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            return room

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Room not found"
    )


@app.put("/rooms/{room_id}")
def update_room(room_id: int, room: Room):

    for r in rooms:
        if r["code"] == room.code and r["id"] != room_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room code already exists"
            )

    for index, r in enumerate(rooms):
        if r["id"] == room_id:

            updated_room = {
                "id": room_id,
                "code": room.code,
                "name": room.name,
                "capacity": room.capacity,
                "status": room.status
            }

            rooms[index] = updated_room

            return {
                "message": "Room updated successfully",
                "room": updated_room
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Room not found"
    )


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):

    for booking in room_bookings:
        if booking["room_id"] == room_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room is being used in bookings"
            )

    for index, room in enumerate(rooms):
        if room["id"] == room_id:
            deleted = rooms.pop(index)

            return {
                "message": "Room deleted successfully",
                "room": deleted
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Room not found"
    )


# =========================
# ROOM BOOKINGS
# =========================

@app.post("/room-bookings", status_code=status.HTTP_201_CREATED)
def create_booking(booking: RoomBooking):

    room = None

    for r in rooms:
        if r["id"] == booking.room_id:
            room = r
            break

    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    if room["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room is not available"
        )

    if booking.student_count > room["capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student count exceeds room capacity"
        )

    for item in room_bookings:
        if (
            item["room_id"] == booking.room_id
            and item["date"] == booking.date
            and item["slot"] == booking.slot
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room already booked for this date and slot"
            )

    new_booking = {
        "id": max([b["id"] for b in room_bookings]) + 1 if room_bookings else 1,
        "room_id": booking.room_id,
        "class_name": booking.class_name,
        "student_count": booking.student_count,
        "date": booking.date,
        "slot": booking.slot
    }

    room_bookings.append(new_booking)

    return {
        "message": "Booking created successfully",
        "booking": new_booking
    }


@app.get("/room-bookings")
def get_bookings():
    return {
        "total": len(room_bookings),
        "room_bookings": room_bookings
    }