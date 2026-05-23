import os
import sqlite3
import pyodbc
from dotenv import load_dotenv
from backEnd.models import (
    StandardRoom, DeluxeRoom, SuiteRoom, 
    Customer, Staff, Booking,
    RoomAlreadyBookedException, InvalidBookingException, RoomNotFoundException
)
from datetime import datetime

# Load environment variables
load_dotenv()

DB_URL = os.getenv("AZURE_SQL_CONNECTIONSTRING") or os.getenv("DATABASE_URL")

def get_db_connection():
    """Dinamik ravishda Azure SQL yoki SQLite ulanishini qaytaradi"""
    if DB_URL:
        # Azure SQL Database ulanishi
        conn_str = DB_URL.replace("Encrypt=True", "Encrypt=yes")
        return pyodbc.connect(conn_str)
    else:
        # Mahalliy SQLite
        conn = sqlite3.connect("hotel.db")
        conn.row_factory = sqlite3.Row
        return conn

def init_db():
    """Ma'lumotlar bazasi jadvallarini yaratadi va boshlang'ich ma'lumotlarni yuklaydi"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    is_sql_server = DB_URL is not None
    
    if is_sql_server:
        # Azure SQL Server uchun jadvallar yaratish
        cursor.execute('''
            IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'rooms')
            CREATE TABLE rooms (
                room_id INT IDENTITY(1,1) PRIMARY KEY,
                room_number NVARCHAR(50) NOT NULL UNIQUE,
                price_per_night FLOAT NOT NULL,
                capacity INT NOT NULL,
                room_type NVARCHAR(50) NOT NULL,
                extra_info NVARCHAR(MAX) NULL
            )
        ''')
        cursor.execute('''
            IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'people')
            CREATE TABLE people (
                id INT IDENTITY(1,1) PRIMARY KEY,
                full_name NVARCHAR(250) NOT NULL,
                email NVARCHAR(250) NOT NULL UNIQUE,
                phone NVARCHAR(50) NOT NULL,
                role NVARCHAR(50) NOT NULL,
                passport_id NVARCHAR(100) NULL,
                position NVARCHAR(150) NULL,
                salary FLOAT NULL
            )
        ''')
        cursor.execute('''
            IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'bookings')
            CREATE TABLE bookings (
                booking_id INT IDENTITY(1,1) PRIMARY KEY,
                room_id INT NOT NULL,
                customer_id INT NOT NULL,
                staff_id INT NULL,
                start_date NVARCHAR(50) NOT NULL,
                end_date NVARCHAR(50) NOT NULL,
                total_days INT NOT NULL,
                total_price FLOAT NOT NULL
            )
        ''')
    else:
        # SQLite uchun jadvallar yaratish
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rooms (
                room_id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_number TEXT NOT NULL UNIQUE,
                price_per_night REAL NOT NULL,
                capacity INTEGER NOT NULL,
                room_type TEXT NOT NULL,
                extra_info TEXT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS people (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL,
                role TEXT NOT NULL,
                passport_id TEXT NULL,
                position TEXT NULL,
                salary REAL NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_id INTEGER NOT NULL,
                customer_id INTEGER NOT NULL,
                staff_id INTEGER NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                total_days INTEGER NOT NULL,
                total_price REAL NOT NULL
            )
        ''')
        
    conn.commit()
    
    # Boshlang'ich (Seed) ma'lumotlarni faqat jadvallar bo'sh bo'lsa kiritish
    cursor.execute("SELECT COUNT(*) FROM rooms")
    row = cursor.fetchone()
    rooms_count = row[0] if row else 0
    
    if rooms_count == 0:
        # Xonalar qo'shish
        default_rooms = [
            ("101", 150000.0, 2, "Standard", None),
            ("102", 150000.0, 2, "Standard", None),
            ("201", 300000.0, 3, "Deluxe", '{"has_mini_bar": true}'),
            ("202", 280000.0, 2, "Deluxe", '{"has_mini_bar": false}'),
            ("301", 600000.0, 4, "Suite", '{"rooms_count": 2}'),
            ("302", 900000.0, 6, "Suite", '{"rooms_count": 3}'),
        ]
        for room in default_rooms:
            cursor.execute(
                "INSERT INTO rooms (room_number, price_per_night, capacity, room_type, extra_info) VALUES (?, ?, ?, ?, ?)",
                room
            )
            
        # Xodimlar va Mijozlar qo'shish
        default_people = [
            ("Oybek Bagibekov", "oybek@grandroyal.uz", "+998901234567", "Staff", None, "Bosh Administrator", 7500000.0),
            ("Jahongir Alimov", "jahongir@gmail.com", "+998912345678", "Customer", "AA1234567", None, None),
            ("Guli Shodieva", "guli@grandroyal.uz", "+998939876543", "Staff", None, "Qabulxona xodimi", 4200000.0),
            ("Madina Sobirova", "madina@mail.ru", "+998944567890", "Customer", "AB7654321", None, None),
        ]
        for p in default_people:
            cursor.execute(
                "INSERT INTO people (full_name, email, phone, role, passport_id, position, salary) VALUES (?, ?, ?, ?, ?, ?, ?)",
                p
            )
            
        conn.commit()
        
        # Boshlang'ich band qilishni qo'shish
        cursor.execute("SELECT id FROM people WHERE role = 'Customer'")
        cust_rows = cursor.fetchall()
        cust_id = cust_rows[0][0] if cust_rows else 1
        
        cursor.execute("SELECT id FROM people WHERE role = 'Staff'")
        staff_rows = cursor.fetchall()
        staff_id = staff_rows[0][0] if staff_rows else 1
        
        cursor.execute("SELECT room_id FROM rooms WHERE room_number = '101'")
        room_row = cursor.fetchone()
        room_id = room_row[0] if room_row else 1
        
        cursor.execute(
            "INSERT INTO bookings (room_id, customer_id, staff_id, start_date, end_date, total_days, total_price) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (room_id, cust_id, staff_id, "2026-05-24", "2026-05-26", 2, 300000.0)
        )
        conn.commit()
        
    conn.close()

# =====================================================================
# DATA SELECTION & POLYMORPHISM (MAPPER METODLAR)
# =====================================================================

def map_row_to_room(row) -> Room:
    """SQL qatorini to'g'ri OYT klassiga (Standart, Deluxe, Suite) polimorfik shakllantiradi"""
    r_id = row[0]
    r_num = row[1]
    r_price = float(row[2])
    r_cap = int(row[3])
    r_type = row[4]
    r_extra = row[5]
    
    if r_type == "Standard":
        return StandardRoom(r_id, r_num, r_price, r_cap)
    elif r_type == "Deluxe":
        import json
        has_minibar = True
        if r_extra:
            try:
                data = json.loads(r_extra)
                has_minibar = data.get("has_mini_bar", True)
            except Exception:
                pass
        return DeluxeRoom(r_id, r_num, r_price, r_cap, has_minibar)
    elif r_type == "Suite":
        import json
        rooms_count = 2
        if r_extra:
            try:
                data = json.loads(r_extra)
                rooms_count = data.get("rooms_count", 2)
            except Exception:
                pass
        return SuiteRoom(r_id, r_num, r_price, r_cap, rooms_count)
    else:
        return StandardRoom(r_id, r_num, r_price, r_cap)

def map_row_to_person(row):
    """SQL qatorini Customer yoki Staff voris klasslariga shakllantiradi"""
    p_id = row[0]
    p_name = row[1]
    p_email = row[2]
    p_phone = row[3]
    p_role = row[4]
    p_passport = row[5]
    p_pos = row[6]
    p_salary = row[7]
    
    if p_role == "Customer":
        return Customer(p_id, p_name, p_email, p_phone, p_passport or "")
    else:
        return Staff(p_id, p_name, p_email, p_phone, p_pos or "", float(p_salary or 0.0))

# =====================================================================
# OVERLAP CHECKER (SANALAR TO'QNAShUVINI TEKShIRISh)
# =====================================================================

def check_room_availability(room_id: int, start_date: str, end_date: str, exclude_booking_id: int = None):
    """
    Belgilangan xonaning yangi sanalarda bo'shligini tekshiradi.
    Agar kesishuv bo'lsa, OYT bo'yicha maxsus RoomAlreadyBookedException tashlaydi.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT room_id, room_number, price_per_night, capacity, room_type, extra_info FROM rooms WHERE room_id = ?", (room_id,))
    room_row = cursor.fetchone()
    if not room_row:
        conn.close()
        raise RoomNotFoundException(f"ID={room_id}")
        
    room = map_row_to_room(room_row)
    
    query = """
        SELECT start_date, end_date, booking_id 
        FROM bookings 
        WHERE room_id = ? AND start_date < ? AND end_date > ?
    """
    params = [room_id, end_date, start_date]
    
    if exclude_booking_id is not None:
        query += " AND booking_id != ?"
        params.append(exclude_booking_id)
        
    cursor.execute(query, params)
    conflict = cursor.fetchone()
    
    if conflict:
        conf_start, conf_end, conf_id = conflict[0], conflict[1], conflict[2]
        conn.close()
        raise RoomAlreadyBookedException(room.room_number, conf_start, conf_end)
        
    conn.close()
    return room
