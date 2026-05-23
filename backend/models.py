from abc import ABC, abstractmethod
from datetime import datetime

# =====================================================================
# CUSTOM EXCEPTIONS (XATOLIKLARNI QAYTA ISHLASH)
# =====================================================================

class HotelException(Exception):
    """Barcha mehmonxona tizimi xatoliklari uchun asosiy klass"""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class RoomAlreadyBookedException(HotelException):
    """Xona belgilangan sanalarda band bo'lsa tashlanadigan xatolik"""
    def __init__(self, room_number: str, start_date: str, end_date: str):
        self.room_number = room_number
        self.start_date = start_date
        self.end_date = end_date
        message = f"Xatolik: {room_number}-xonani [{start_date}] dan [{end_date}] gacha band qilib bo'lmaydi. Bu vaqtda xona band!"
        super().__init__(message)

class InvalidBookingException(HotelException):
    """Band qilish ma'lumotlari noto'g'ri bo'lsa tashlanadigan xatolik"""
    def __init__(self, message: str):
        super().__init__(message)

class RoomNotFoundException(HotelException):
    """Xona topilmasa tashlanadigan xatolik"""
    def __init__(self, room_number: str):
        self.room_number = room_number
        super().__init__(f"Xatolik: {room_number}-raqamli xona tizimda mavjud emas!")

# =====================================================================
# ABSTRAKSIYA: ROOM (XONA) ASOSIY KLASSI
# =====================================================================

class Room(ABC):
    """Xonalar uchun mavhum (abstract) klass"""
    def __init__(self, room_id: int, room_number: str, price_per_night: float, capacity: int):
        self.room_id = room_id
        self.room_number = room_number
        self.price_per_night = price_per_night
        self.capacity = capacity
        self.is_active = True

    @abstractmethod
    def get_room_type(self) -> str:
        """Xona turini qaytaruvchi mavhum metod"""
        pass

    @abstractmethod
    def get_amenities(self) -> list[str]:
        """Xona qulayliklarini qaytaruvchi mavhum metod"""
        pass

    def get_details(self) -> dict:
        """Xona haqida umumiy ma'lumot (abstraksiya orqali birlashtirilgan)"""
        return {
            "room_id": self.room_id,
            "room_number": self.room_number,
            "price_per_night": self.price_per_night,
            "capacity": self.capacity,
            "room_type": self.get_room_type(),
            "amenities": self.get_amenities()
        }

# =====================================================================
# VORISLIK: STANDARTRoom, DELUXERoom, SUITERoom
# =====================================================================

class StandardRoom(Room):
    """Oddiy xona klassi - Room klassidan voris oladi"""
    def get_room_type(self) -> str:
        return "Standard"

    def get_amenities(self) -> list[str]:
        return ["Tezkor Wi-Fi", "Televizor", "Konditsioner", "Dush"]

class DeluxeRoom(Room):
    """Lyuks xona klassi - Room klassidan voris oladi"""
    def __init__(self, room_id: int, room_number: str, price_per_night: float, capacity: int, has_mini_bar: bool = True):
        super().__init__(room_id, room_number, price_per_night, capacity)
        self.has_mini_bar = has_mini_bar

    def get_room_type(self) -> str:
        return "Deluxe"

    def get_amenities(self) -> list[str]:
        amenities = ["Tezkor Wi-Fi", "4K Smart TV", "Konditsioner", "Dush va Vanna", "Chiroyli Manzara"]
        if self.has_mini_bar:
            amenities.append("Mini-bar")
        return amenities

class SuiteRoom(Room):
    """Super Lyuks (Suite) xona klassi - Room klassidan voris oladi"""
    def __init__(self, room_id: int, room_number: str, price_per_night: float, capacity: int, rooms_count: int = 2):
        super().__init__(room_id, room_number, price_per_night, capacity)
        self.rooms_count = rooms_count

    def get_room_type(self) -> str:
        return "Suite"

    def get_amenities(self) -> list[str]:
        return [
            "Tezkor Wi-Fi", "4K Smart TV (xonalarda)", "Klimat-kontrol", 
            "Jakuzy", "Mehmonxona xonasi", "Shaxsiy Seyf", "Bepul Nonushta"
        ]

# =====================================================================
# ABSTRAKSIYA: PERSON (SHAXS) ASOSIY KLASSI
# =====================================================================

class Person(ABC):
    """Insonlar uchun mavhum (abstract) klass"""
    def __init__(self, person_id: int, full_name: str, email: str, phone: str):
        self.person_id = person_id
        self.full_name = full_name
        self.email = email
        self.phone = phone

    @abstractmethod
    def get_role(self) -> str:
        """Shaxsning rolini qaytaruvchi mavhum metod"""
        pass

    def get_profile(self) -> dict:
        return {
            "id": self.person_id,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "role": self.get_role()
        }

# =====================================================================
# VORISLIK: CUSTOMER VA STAFF (MIJOZ VA XODIM)
# =====================================================================

class Customer(Person):
    """Mijoz klassi - Person klassidan voris oladi"""
    def __init__(self, person_id: int, full_name: str, email: str, phone: str, passport_id: str):
        super().__init__(person_id, full_name, email, phone)
        self.passport_id = passport_id

    def get_role(self) -> str:
        return "Customer"

    def get_profile(self) -> dict:
        profile = super().get_profile()
        profile["passport_id"] = self.passport_id
        return profile

class Staff(Person):
    """Xodim klassi - Person klassidan voris oladi"""
    def __init__(self, person_id: int, full_name: str, email: str, phone: str, position: str, salary: float):
        super().__init__(person_id, full_name, email, phone)
        self.position = position
        self.salary = salary

    def get_role(self) -> str:
        return "Staff"

    def get_profile(self) -> dict:
        profile = super().get_profile()
        profile["position"] = self.position
        profile["salary"] = self.salary
        return profile

# =====================================================================
# BOOKING (BAND QILISH) METODLARI
# =====================================================================

class Booking:
    """Xonani band qilish haqida ma'lumot saqlovchi klass"""
    def __init__(self, booking_id: int, room: Room, customer: Customer, start_date: datetime, end_date: datetime, staff: Staff = None):
        if start_date >= end_date:
            raise InvalidBookingException("Ketish sanasi kelish sanasidan keyin bo'lishi shart!")
        
        self.booking_id = booking_id
        self.room = room
        self.customer = customer
        self.start_date = start_date
        self.end_date = end_date
        self.staff = staff
        self.total_days = (end_date - start_date).days
        self.total_price = self.total_days * room.price_per_night

    def get_booking_details(self) -> dict:
        return {
            "booking_id": self.booking_id,
            "room": self.room.get_details(),
            "customer": self.customer.get_profile(),
            "staff": self.staff.get_profile() if self.staff else None,
            "start_date": self.start_date.strftime("%Y-%m-%d"),
            "end_date": self.end_date.strftime("%Y-%m-%d"),
            "total_days": self.total_days,
            "total_price": self.total_price
        }
