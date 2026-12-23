from pydantic import BaseModel, Field
from datetime import date
from datetime import datetime, timedelta
from database import get_reservation, cancel_reservation

class Reservation(BaseModel):
    customer_name: str
    reservation_date: date
    reservation_time: str
    guests: int = Field(gt=0, le=6)

from database import save_reservation

def create_reservation(
    customer_name: str,
    reservation_date: str,
    reservation_time: str,
    guests: int
):
    try:
        booking = Reservation(
            customer_name=customer_name,
            reservation_date=reservation_date,
            reservation_time=reservation_time,
            guests=guests
        )

        if is_slot_booked(
            reservation_date,
            reservation_time
        ):
            return {
                "success": False,
                "message": "This time slot is already booked."
            }

        booking_id = save_reservation(booking)

        return {
            "success": True,
            "booking_id": booking_id,
            "message": "Reservation saved successfully."
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }
    
from database import is_slot_booked

def check_availability(date: str, time: str, guests: int):

    if guests <= 0 or guests > 6:
        return "Invalid guest count."

    if is_slot_booked(date, time):
        return f"No tables available at {time} on {date}."

    return f"A table is available for {guests} guests at {time} on {date}."

def cancel_customer_reservation(booking_id):
    booking = get_reservation(booking_id)

    if booking is None:
        return {
            "success": False,
            "message": "Reservation not found."
        }

    booking_time = datetime.strptime(
        booking[2] + " " + booking[3],
        "%Y-%m-%d %H:%M"
    )

    if booking_time - datetime.now() < timedelta(hours=2):
        return {
            "success": False,
            "message": "Cancellation is not allowed within 2 hours of booking."
        }

    cancel_reservation(booking_id)

    return {
        "success": True,
        "message": "Reservation cancelled successfully."
    }