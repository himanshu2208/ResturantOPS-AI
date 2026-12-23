
import os
from dotenv import load_dotenv
from google import genai
from tools import Reservation
from tools import (
    check_availability,
    create_reservation,
    cancel_customer_reservation
)
load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

chat = client.chats.create(
    model="gemini-3.8-flash",
    config={
        "tools": [check_availability]
    }
)

response = chat.send_message(
    "Check availability for 2 guests on 2026-12-25 at 20:00."
)

print(response.text)

chat = client.chats.create(
    model="gemini-3.8-flash",
    config={
        "tools": [
            check_availability,
            create_reservation
        ]
    }
)

response = chat.send_message(
    "I want to reserve a table for Rahul for 2 guests "
    "on 2026-12-25 at 20:00. Please check availability "
    "and validate the reservation details."
)

print(response.text)