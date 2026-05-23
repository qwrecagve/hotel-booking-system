from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class RoomCreate(BaseModel):
    room_number: str = Field(..., description="Xona raqami, masalan: 101, 204")
    price_per_night: float = Field(..., gt=0, description="Bir kecha uchun narx (so'mda)")
    capacity: int = Field(..., gt=0, description="Xona sig'imi (kishi soni)")
    room_type: str = Field(..., description="Xona turi: Standard, Deluxe, Suite")
    extra_info: Optional[str] = Field(None, description="Qo'shimcha ma'lumotlar (JSON formatida)")

class CustomerCreate(BaseModel):
    full_name: str = Field(..., min_length=3, description="Mijozning to'liq ismi")
    email: EmailStr = Field(..., description="Mijoz elektron pochtasi")
    phone: str = Field(..., description="Mijoz telefon raqami")
    passport_id: str = Field(..., min_length=5, description="Mijoz pasport seriyasi va raqami")

class StaffCreate(BaseModel):
    full_name: str = Field(..., min_length=3, description="Xodimning to'liq ismi")
    email: EmailStr = Field(..., description="Xodim elektron pochtasi")
    phone: str = Field(..., description="Xodim telefon raqami")
    position: str = Field(..., description="Xodim lavozimi, masalan: Administrator, Qabulxona")
    salary: float = Field(..., gt=0, description="Xodim oylik maoshi (so'mda)")

class BookingCreate(BaseModel):
    room_id: int = Field(..., description="Tizimdagi xona IDsi")
    customer_id: int = Field(..., description="Tizimdagi mijoz IDsi")
    staff_id: Optional[int] = Field(None, description="Ro'yxatga olgan xodim IDsi (ixtiyoriy)")
    start_date: str = Field(..., description="Kelish sanasi (YYYY-MM-DD)")
    end_date: str = Field(..., description="Ketish sanasi (YYYY-MM-DD)")
