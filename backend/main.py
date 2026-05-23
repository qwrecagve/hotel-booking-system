import os
from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from backEnd.database import (
    get_db_connection, init_db, map_row_to_room, map_row_to_person,
    check_room_availability
)
from backEnd.models import (
    Booking, RoomAlreadyBookedException, InvalidBookingException, RoomNotFoundException
)
from backEnd.schemas import RoomCreate, CustomerCreate, StaffCreate, BookingCreate
from datetime import datetime

app = FastAPI(
    title="Grand Royal - Hotel Booking System API",
    description="OOP va Exception Handling asosida qurilgan mehmonxonani band qilish tizimi APIsi"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup
@app.on_event("startup")
def startup_event():
    init_db()

# =====================================================================
# ROOMS API
# =====================================================================

@app.get("/api/rooms")
def get_rooms():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT room_id, room_number, price_per_night, capacity, room_type, extra_info FROM rooms")
    rows = cursor.fetchall()
    
    rooms = []
    for r in rows:
        room_obj = map_row_to_room(r)
        rooms.append(room_obj.get_details())
        
    conn.close()
    return {"status": "success", "count": len(rooms), "data": rooms}

@app.post("/api/rooms", status_code=status.HTTP_201_CREATED)
def create_room(room: RoomCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Xona takrorlanmasligini tekshirish
    cursor.execute("SELECT COUNT(*) FROM rooms WHERE room_number = ?", (room.room_number,))
    exists = cursor.fetchone()[0]
    if exists > 0:
        conn.close()
        raise HTTPException(status_code=400, detail=f"Xatolik: {room.room_number}-raqamli xona allaqachon mavjud!")
        
    try:
        cursor.execute(
            "INSERT INTO rooms (room_number, price_per_night, capacity, room_type, extra_info) VALUES (?, ?, ?, ?, ?)",
            (room.room_number, room.price_per_night, room.capacity, room.room_type, room.extra_info)
        )
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=f"Tizim xatoligi: {str(e)}")
        
    conn.close()
    return {"status": "success", "message": f"{room.room_number}-xona muvaffaqiyatli qo'shildi!"}

# =====================================================================
# PEOPLE API (CUSTOMERS & STAFF)
# =====================================================================

@app.get("/api/people/customers")
def get_customers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, full_name, email, phone, role, passport_id, position, salary FROM people WHERE role = 'Customer'")
    rows = cursor.fetchall()
    
    customers = []
    for r in rows:
        cust = map_row_to_person(r)
        customers.append(cust.get_profile())
        
    conn.close()
    return {"status": "success", "data": customers}

@app.post("/api/people/customers", status_code=status.HTTP_201_CREATED)
def create_customer(cust: CustomerCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Email takrorlanmasligini tekshirish
    cursor.execute("SELECT COUNT(*) FROM people WHERE email = ?", (cust.email,))
    if cursor.fetchone()[0] > 0:
        conn.close()
        raise HTTPException(status_code=400, detail="Ushbu elektron pochta manzili allaqachon ro'yxatdan o'tgan!")
        
    try:
        cursor.execute(
            "INSERT INTO people (full_name, email, phone, role, passport_id, position, salary) VALUES (?, ?, ?, ?, ?, NULL, NULL)",
            (cust.full_name, cust.email, cust.phone, "Customer", cust.passport_id)
        )
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=str(e))
        
    conn.close()
    return {"status": "success", "message": f"Mijoz {cust.full_name} tizimga qo'shildi!"}

@app.get("/api/people/staff")
def get_staff():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, full_name, email, phone, role, passport_id, position, salary FROM people WHERE role = 'Staff'")
    rows = cursor.fetchall()
    
    staff_list = []
    for r in rows:
        st = map_row_to_person(r)
        staff_list.append(st.get_profile())
        
    conn.close()
    return {"status": "success", "data": staff_list}

@app.post("/api/people/staff", status_code=status.HTTP_201_CREATED)
def create_staff(st: StaffCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM people WHERE email = ?", (st.email,))
    if cursor.fetchone()[0] > 0:
        conn.close()
        raise HTTPException(status_code=400, detail="Ushbu elektron pochta manzili allaqachon ro'yxatdan o'tgan!")
        
    try:
        cursor.execute(
            "INSERT INTO people (full_name, email, phone, role, passport_id, position, salary) VALUES (?, ?, ?, ?, NULL, ?, ?)",
            (st.full_name, st.email, st.phone, "Staff", st.position, st.salary)
        )
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=str(e))
        
    conn.close()
    return {"status": "success", "message": f"Xodim {st.full_name} tizimga qo'shildi!"}

# =====================================================================
# BOOKINGS API (CHALLENGING TRANSACTION & EXCEPTION LAYER)
# =====================================================================

@app.get("/api/bookings")
def get_bookings():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            b.booking_id, b.start_date, b.end_date, b.total_days, b.total_price,
            r.room_id, r.room_number, r.price_per_night, r.capacity, r.room_type, r.extra_info,
            c.id, c.full_name, c.email, c.phone, c.role, c.passport_id, c.position, c.salary,
            s.id, s.full_name, s.email, s.phone, s.role, s.passport_id, s.position, s.salary
        FROM bookings b
        JOIN rooms r ON b.room_id = r.room_id
        JOIN people c ON b.customer_id = c.id
        LEFT JOIN people s ON b.staff_id = s.id
        ORDER BY b.booking_id DESC
    """)
    rows = cursor.fetchall()
    
    bookings = []
    for row in rows:
        room = map_row_to_room(row[5:11])
        customer = map_row_to_person(row[11:19])
        staff = None
        if row[19] is not None:
            staff = map_row_to_person(row[19:27])
            
        start_dt = datetime.strptime(row[1], "%Y-%m-%d")
        end_dt = datetime.strptime(row[2], "%Y-%m-%d")
        
        b_obj = Booking(row[0], room, customer, start_dt, end_dt, staff)
        bookings.append(b_obj.get_booking_details())
        
    conn.close()
    return {"status": "success", "data": bookings}

@app.post("/api/bookings", status_code=status.HTTP_201_CREATED)
def create_booking(booking: BookingCreate):
    try:
        start_dt = datetime.strptime(booking.start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(booking.end_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Sana formati noto'g'ri (YYYY-MM-DD bo'lishi lozim)!")
        
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, full_name, email, phone, role, passport_id, position, salary FROM people WHERE id = ? AND role = 'Customer'", (booking.customer_id,))
    c_row = cursor.fetchone()
    if not c_row:
        conn.close()
        raise HTTPException(status_code=404, detail="Mijoz topilmadi!")
    customer = map_row_to_person(c_row)
    
    staff = None
    if booking.staff_id:
        cursor.execute("SELECT id, full_name, email, phone, role, passport_id, position, salary FROM people WHERE id = ? AND role = 'Staff'", (booking.staff_id,))
        s_row = cursor.fetchone()
        if not s_row:
            conn.close()
            raise HTTPException(status_code=404, detail="Mas'ul xodim topilmadi!")
        staff = map_row_to_person(s_row)
        
    try:
        room = check_room_availability(booking.room_id, booking.start_date, booking.end_date)
        booking_model = Booking(0, room, customer, start_dt, end_dt, staff)
        
        cursor.execute(
            "INSERT INTO bookings (room_id, customer_id, staff_id, start_date, end_date, total_days, total_price) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                booking.room_id, 
                booking.customer_id, 
                booking.staff_id, 
                booking.start_date, 
                booking.end_date, 
                booking_model.total_days, 
                booking_model.total_price
            )
        )
        conn.commit()
    except (RoomNotFoundException, RoomAlreadyBookedException, InvalidBookingException) as e:
        conn.close()
        raise HTTPException(
            status_code=400,
            detail={
                "error_type": e.__class__.__name__,
                "message": e.message if hasattr(e, 'message') else str(e)
            }
        )
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=str(e))
        
    conn.close()
    return {"status": "success", "message": f"{room.room_number}-xona muvaffaqiyatli band qilindi!"}

@app.delete("/api/bookings/{booking_id}")
def cancel_booking(booking_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM bookings WHERE booking_id = ?", (booking_id,))
    if cursor.fetchone()[0] == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Band qilish yozuvi topilmadi!")
        
    try:
        cursor.execute("DELETE FROM bookings WHERE booking_id = ?", (booking_id,))
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=str(e))
        
    conn.close()
    return {"status": "success", "message": "Band qilish muvaffaqiyatli bekor qilindi!"}

# =====================================================================
# SERVING THE FRONTEND
# =====================================================================

frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontEnd"))

@app.get("/")
def read_root():
    index_file = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Grand Royal Hotel Booking System backEnd is running! Frontend is not compiled."}

app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
