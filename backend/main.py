from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import os
import sqlite3

from .database import (
    init_db, get_db_connection, check_room_availability,
    load_room_from_row, load_customer_from_row, load_staff_from_row
)
from .models import (
    Booking, RoomAlreadyBookedException, InvalidBookingException, 
    RoomNotFoundException, StandardRoom, DeluxeRoom, SuiteRoom, Customer, Staff
)
from .schemas import RoomCreate, CustomerCreate, StaffCreate, BookingCreate

app = FastAPI(
    title="Mehmonxona Band Qilish Tizimi (Hotel Booking API)", 
    version="1.0.0",
    description="OOP va Exception Handling asosida qurilgan mehmonxona tizimi"
)

# CORS sozlamalari
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.on_event("startup")
def startup_event():
    # Ma'lumotlar bazasini va dastlabki ma'lumotlarni yuklash
    init_db()

# =====================================================================
# API ENDPOINTS: ROOMS (XONALAR)
# =====================================================================

@app.get("/api/rooms", tags=["Xonalar"])
def get_rooms():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM rooms ORDER BY room_number")
    rows = cursor.fetchall()
    conn.close()
    
    rooms_list = []
    for row in rows:
        # DB qatorini haqiqiy OOP Room obyektiga aylantiramiz (Polimorfizm va Vorislik namoyishi)
        room_obj = load_room_from_row(row)
        # Obyektdan abstraksiya yordamida tafsilotlarni olamiz
        rooms_list.append(room_obj.get_details())
        
    return {"status": "success", "count": len(rooms_list), "data": rooms_list}

@app.post("/api/rooms", tags=["Xonalar"])
def create_room(data: RoomCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO rooms (room_number, price_per_night, capacity, room_type, extra_info) VALUES (?, ?, ?, ?, ?)",
            (data.room_number, data.price_per_night, data.capacity, data.room_type, data.extra_info)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"{data.room_number}-raqamli xona allaqachon mavjud!"
        )
    conn.close()
    return {"status": "success", "message": f"{data.room_number}-xona muvaffaqiyatli qo'shildi!"}

# =====================================================================
# API ENDPOINTS: PEOPLE (MIJOZLAR VA XODIMLAR)
# =====================================================================

@app.get("/api/people/customers", tags=["Insonlar (Mijoz & Xodim)"])
def get_customers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM people WHERE role = 'Customer' ORDER BY person_id DESC")
    rows = cursor.fetchall()
    conn.close()
    
    customers_list = []
    for row in rows:
        cust_obj = load_customer_from_row(row)
        customers_list.append(cust_obj.get_profile())
        
    return {"status": "success", "count": len(customers_list), "data": customers_list}

@app.post("/api/people/customers", tags=["Insonlar (Mijoz & Xodim)"])
def create_customer(data: CustomerCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO people (full_name, email, phone, role, passport_id) 
            VALUES (?, ?, ?, 'Customer', ?)
        """, (data.full_name, data.email, data.phone, data.passport_id))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Kiritilgan email ({data.email}) boshqa foydalanuvchiga tegishli!"
        )
    conn.close()
    return {"status": "success", "message": f"Mijoz {data.full_name} muvaffaqiyatli yaratildi!"}

@app.get("/api/people/staff", tags=["Insonlar (Mijoz & Xodim)"])
def get_staff():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM people WHERE role = 'Staff' ORDER BY person_id DESC")
    rows = cursor.fetchall()
    conn.close()
    
    staff_list = []
    for row in rows:
        staff_obj = load_staff_from_row(row)
        staff_list.append(staff_obj.get_profile())
        
    return {"status": "success", "count": len(staff_list), "data": staff_list}

@app.post("/api/people/staff", tags=["Insonlar (Mijoz & Xodim)"])
def create_staff(data: StaffCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO people (full_name, email, phone, role, position, salary) 
            VALUES (?, ?, ?, 'Staff', ?, ?)
        """, (data.full_name, data.email, data.phone, data.position, data.salary))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Kiritilgan email ({data.email}) boshqa foydalanuvchiga tegishli!"
        )
    conn.close()
    return {"status": "success", "message": f"Xodim {data.full_name} muvaffaqiyatli yaratildi!"}

# =====================================================================
# API ENDPOINTS: BOOKINGS (BAND QILISHLAR & EXCEPTION HANDLING)
# =====================================================================

@app.get("/api/bookings", tags=["Band Qilishlar"])
def get_bookings():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT b.booking_id, b.start_date, b.end_date, b.total_price,
               r.room_id, r.room_number, r.price_per_night, r.capacity, r.room_type, r.extra_info,
               c.person_id as cust_id, c.full_name as cust_name, c.email as cust_email, c.phone as cust_phone, c.passport_id as cust_passport,
               s.person_id as staff_id, s.full_name as staff_name, s.email as staff_email, s.phone as staff_phone, s.position as staff_pos, s.salary as staff_sal
        FROM bookings b
        JOIN rooms r ON b.room_id = r.room_id
        JOIN people c ON b.customer_id = c.person_id
        LEFT JOIN people s ON b.staff_id = s.person_id
        ORDER BY b.booking_id DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    
    bookings_list = []
    for row in rows:
        # Recreate OOP Rooms, Customers, Staff to construct OOP Booking object
        # This shows aggregation and how objects work together
        
        # 1. Reconstruct Room Object
        room_extra_info = row["extra_info"]
        room_type = row["room_type"]
        room_id = row["room_id"]
        room_number = row["room_number"]
        price = row["price_per_night"]
        capacity = row["capacity"]
        
        if room_type == "Standard":
            room_obj = StandardRoom(room_id, room_number, price, capacity)
        elif room_type == "Deluxe":
            import json
            extra = json.loads(room_extra_info) if room_extra_info else {}
            room_obj = DeluxeRoom(room_id, room_number, price, capacity, extra.get("has_mini_bar", True))
        elif room_type == "Suite":
            import json
            extra = json.loads(room_extra_info) if room_extra_info else {}
            room_obj = SuiteRoom(room_id, room_number, price, capacity, extra.get("rooms_count", 2))
            
        # 2. Reconstruct Customer Object
        customer_obj = Customer(
            person_id=row["cust_id"],
            full_name=row["cust_name"],
            email=row["cust_email"],
            phone=row["cust_phone"],
            passport_id=row["cust_passport"]
        )
        
        # 3. Reconstruct Staff Object
        staff_obj = None
        if row["staff_id"]:
            staff_obj = Staff(
                person_id=row["staff_id"],
                full_name=row["staff_name"],
                email=row["staff_email"],
                phone=row["staff_phone"],
                position=row["staff_pos"],
                salary=row["staff_sal"]
            )
            
        # 4. Reconstruct Booking OOP Object
        start_date = datetime.strptime(row["start_date"], "%Y-%m-%d")
        end_date = datetime.strptime(row["end_date"], "%Y-%m-%d")
        
        try:
            booking_obj = Booking(
                booking_id=row["booking_id"],
                room=room_obj,
                customer=customer_obj,
                start_date=start_date,
                end_date=end_date,
                staff=staff_obj
            )
            bookings_list.append(booking_obj.get_booking_details())
        except Exception as e:
            # Skip invalid entries just in case, but database should have clean data
            pass
            
    return {"status": "success", "count": len(bookings_list), "data": bookings_list}

@app.post("/api/bookings", tags=["Band Qilishlar"])
def create_booking(data: BookingCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. Fetch Room from DB
        cursor.execute("SELECT * FROM rooms WHERE room_id = ?", (data.room_id,))
        room_row = cursor.fetchone()
        if not room_row:
            raise RoomNotFoundException(f"ID: {data.room_id}")
            
        room_obj = load_room_from_row(room_row)
        
        # 2. Fetch Customer from DB
        cursor.execute("SELECT * FROM people WHERE person_id = ? AND role = 'Customer'", (data.customer_id,))
        cust_row = cursor.fetchone()
        if not cust_row:
            raise InvalidBookingException(f"ID: {data.customer_id} raqamli Mijoz tizimda topilmadi!")
            
        customer_obj = load_customer_from_row(cust_row)
        
        # 3. Fetch Staff if specified
        staff_obj = None
        if data.staff_id:
            cursor.execute("SELECT * FROM people WHERE person_id = ? AND role = 'Staff'", (data.staff_id,))
            staff_row = cursor.fetchone()
            if not staff_row:
                raise InvalidBookingException(f"ID: {data.staff_id} raqamli Xodim tizimda topilmadi!")
            staff_obj = load_staff_from_row(staff_row)
            
        # 4. Convert Dates & Instantiate Booking OOP object to trigger date validity checks
        try:
            start_date_dt = datetime.strptime(data.start_date, "%Y-%m-%d")
            end_date_dt = datetime.strptime(data.end_date, "%Y-%m-%d")
        except ValueError:
            raise InvalidBookingException("Sana formati noto'g'ri. YYYY-MM-DD ko'rinishida bo'lishi shart!")
            
        # Booking obyekti ichki tekshiruvlarini (kelish < ketish) ishga tushirish uchun obyekt yaratamiz
        booking_obj = Booking(
            booking_id=0,
            room=room_obj,
            customer=customer_obj,
            start_date=start_date_dt,
            end_date=end_date_dt,
            staff=staff_obj
        )
        
        # 5. Check Room Availability & Overlaps
        # Agar bitta xonani bir vaqtda 2 marta band qilmoqchi bo'linsa,
        # u holda RoomAlreadyBookedException xatoligi tashlanadi! (TALABGA JAVOB)
        check_room_availability(data.room_id, data.start_date, data.end_date)
        
        # 6. Save to DB
        cursor.execute("""
            INSERT INTO bookings (room_id, customer_id, staff_id, start_date, end_date, total_price)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data.room_id,
            data.customer_id,
            data.staff_id,
            data.start_date,
            data.end_date,
            booking_obj.total_price
        ))
        conn.commit()
        
    except (RoomNotFoundException, RoomAlreadyBookedException, InvalidBookingException) as e:
        conn.close()
        # Custom Exceptionlarni tutamiz va ularni front-end tushuna olishi uchun status_code=400 da qaytaramiz
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail={
                "error_type": e.__class__.__name__,
                "message": e.message if hasattr(e, 'message') else str(e)
            }
        )
    except Exception as e:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_type": "InternalServerError", "message": f"Tizim xatoligi: {str(e)}"}
        )
        
    conn.close()
    return {
        "status": "success", 
        "message": f"{room_obj.room_number}-xona muvaffaqiyatli band qilindi!",
        "data": {
            "room_number": room_obj.room_number,
            "customer_name": customer_obj.full_name,
            "start_date": data.start_date,
            "end_date": data.end_date,
            "total_days": booking_obj.total_days,
            "total_price": booking_obj.total_price
        }
    }

@app.delete("/api/bookings/{booking_id}", tags=["Band Qilishlar"])
def cancel_booking(booking_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Band qilingan buyurtma topilmadi!")
        
    cursor.execute("DELETE FROM bookings WHERE booking_id = ?", (booking_id,))
    conn.commit()
    conn.close()
    return {"status": "success", "message": "Band qilish muvaffaqiyatli bekor qilindi!"}

# Serve Frontend static files
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
