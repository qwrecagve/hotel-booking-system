import sqlite3
import os
import json
from datetime import datetime
from .models import (
    StandardRoom, DeluxeRoom, SuiteRoom, 
    Customer, Staff, RoomAlreadyBookedException, Room
)

DB_PATH = os.path.join(os.path.dirname(__file__), "hotel.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Rooms Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT UNIQUE NOT NULL,
            price_per_night REAL NOT NULL,
            capacity INTEGER NOT NULL,
            room_type TEXT NOT NULL,
            extra_info TEXT
        )
    """)

    # People (Customers and Staff) Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS people (
            person_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            role TEXT NOT NULL,
            passport_id TEXT,
            position TEXT,
            salary REAL
        )
    """)

    # Bookings Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_id INTEGER NOT NULL,
            customer_id INTEGER NOT NULL,
            staff_id INTEGER,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            total_price REAL NOT NULL,
            FOREIGN KEY (room_id) REFERENCES rooms(room_id),
            FOREIGN KEY (customer_id) REFERENCES people(person_id),
            FOREIGN KEY (staff_id) REFERENCES people(person_id)
        )
    """)

    # Seed Initial Data if empty
    cursor.execute("SELECT COUNT(*) FROM rooms")
    if cursor.fetchone()[0] == 0:
        # Seed Rooms
        rooms_data = [
            ("101", 150000.0, 2, "Standard", None),
            ("102", 150000.0, 2, "Standard", None),
            ("201", 300000.0, 3, "Deluxe", json.dumps({"has_mini_bar": True})),
            ("202", 280000.0, 2, "Deluxe", json.dumps({"has_mini_bar": False})),
            ("301", 600000.0, 4, "Suite", json.dumps({"rooms_count": 2})),
            ("302", 900000.0, 6, "Suite", json.dumps({"rooms_count": 3}))
        ]
        cursor.executemany(
            "INSERT INTO rooms (room_number, price_per_night, capacity, room_type, extra_info) VALUES (?, ?, ?, ?, ?)",
            rooms_data
        )

        # Seed Staff
        staff_data = [
            ("Oybek Baqibekov", "oybek@hotel.uz", "+998901234567", "Staff", None, "Menejer", 8000000.0),
            ("Zilola Karimova", "zilola@hotel.uz", "+998933216547", "Staff", None, "Administrator", 5000000.0)
        ]
        cursor.executemany(
            "INSERT INTO people (full_name, email, phone, role, passport_id, position, salary) VALUES (?, ?, ?, ?, ?, ?, ?)",
            staff_data
        )

        # Seed Customers
        customer_data = [
            ("Jahongir Aliyev", "jahongir@mail.com", "+998947778899", "Customer", "AC1234567", None, None),
            ("Madina Sobirova", "madina@mail.com", "+998991112233", "Customer", "AD7654321", None, None)
        ]
        cursor.executemany(
            "INSERT INTO people (full_name, email, phone, role, passport_id, position, salary) VALUES (?, ?, ?, ?, ?, ?, ?)",
            customer_data
        )

        # Seed initial Booking
        # Let's book Room 101 (ID 1) for Jahongir (ID 3, since staff are 1 and 2)
        # Standard price: 150000 * 2 days = 300000
        cursor.execute("""
            INSERT INTO bookings (room_id, customer_id, staff_id, start_date, end_date, total_price)
            VALUES (1, 3, 1, '2026-05-24', '2026-05-26', 300000.0)
        """)

    conn.commit()
    conn.close()

def load_room_from_row(row) -> Room:
    """Helper: DB qatoridan OOP Xona obyektini yaratadi (Abstraksiya & Vorislik isboti)"""
    room_id = row["room_id"]
    room_number = row["room_number"]
    price = row["price_per_night"]
    capacity = row["capacity"]
    room_type = row["room_type"]
    
    if room_type == "Standard":
        return StandardRoom(room_id, room_number, price, capacity)
    elif room_type == "Deluxe":
        extra = json.loads(row["extra_info"]) if row["extra_info"] else {}
        return DeluxeRoom(room_id, room_number, price, capacity, extra.get("has_mini_bar", True))
    elif room_type == "Suite":
        extra = json.loads(row["extra_info"]) if row["extra_info"] else {}
        return SuiteRoom(room_id, room_number, price, capacity, extra.get("rooms_count", 2))
    else:
        raise ValueError(f"Noma'lum xona turi: {room_type}")

def load_customer_from_row(row) -> Customer:
    """Helper: DB qatoridan OOP Mijoz obyektini yaratadi"""
    return Customer(
        person_id=row["person_id"],
        full_name=row["full_name"],
        email=row["email"],
        phone=row["phone"],
        passport_id=row["passport_id"]
    )

def load_staff_from_row(row) -> Staff:
    """Helper: DB qatoridan OOP Xodim obyektini yaratadi"""
    return Staff(
        person_id=row["person_id"],
        full_name=row["full_name"],
        email=row["email"],
        phone=row["phone"],
        position=row["position"],
        salary=row["salary"]
    )

def check_room_availability(room_id: int, start_date_str: str, end_date_str: str, exclude_booking_id: int = None):
    """
    Belgilangan xonaning ushbu sanalarda band yoki bo'shligini tekshiradi.
    Agar band bo'lsa, RoomAlreadyBookedException chiqaradi (Exception Handling isboti).
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Kelish va ketish sanalari to'g'riligini tekshirish
    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Sana formati noto'g'ri. YYYY-MM-DD ko'rinishida bo'lishi shart!")
        
    if start_date >= end_date:
        raise ValueError("Ketish sanasi kelish sanasidan keyin bo'lishi shart!")

    # Check for overlaps
    # Overlap formula: (start1 < end2) AND (end1 > start2)
    query = """
        SELECT b.booking_id, b.start_date, b.end_date, r.room_number 
        FROM bookings b
        JOIN rooms r ON b.room_id = r.room_id
        WHERE b.room_id = ? AND (b.start_date < ? AND b.end_date > ?)
    """
    params = [room_id, end_date_str, start_date_str]
    
    if exclude_booking_id:
        query += " AND b.booking_id != ?"
        params.append(exclude_booking_id)
        
    cursor.execute(query, params)
    conflict = cursor.fetchone()
    
    if conflict:
        room_number = conflict["room_number"]
        conf_start = conflict["start_date"]
        conf_end = conflict["end_date"]
        conn.close()
        raise RoomAlreadyBookedException(room_number, conf_start, conf_end)
        
    conn.close()
    return True
