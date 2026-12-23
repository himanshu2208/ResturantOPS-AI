import sqlite3

def create_table():
    conn = sqlite3.connect("reservations.db")

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            reservation_date TEXT NOT NULL,
            reservation_time TEXT NOT NULL,
            guests INTEGER NOT NULL
        )
    """)

    conn.commit()
    conn.close()

create_table()

def save_reservation(booking):
    conn = sqlite3.connect("reservations.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO reservations
        (customer_name, reservation_date, reservation_time, guests)
        VALUES (?, ?, ?, ?)
    """, (
        booking.customer_name,
        str(booking.reservation_date),
        booking.reservation_time,
        booking.guests
    ))

    conn.commit()

    booking_id = cursor.lastrowid

    conn.close()

    return booking_id

def get_reservations():
    conn = sqlite3.connect("reservations.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM reservations")

    rows = cursor.fetchall()

    conn.close()

    return rows

def cancel_reservation(booking_id):
    conn = sqlite3.connect("reservations.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM reservations WHERE id = ?",
        (booking_id,)
    )

    conn.commit()

    deleted = cursor.rowcount

    conn.close()

    return deleted

def update_reservation(booking_id, guests):
    conn = sqlite3.connect("reservations.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE reservations SET guests = ? WHERE id = ?",
        (guests, booking_id)
    )

    conn.commit()

    updated = cursor.rowcount

    conn.close()

    return updated

def is_slot_booked(reservation_date, reservation_time):
    conn = sqlite3.connect("reservations.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id FROM reservations
        WHERE reservation_date = ?
        AND reservation_time = ?
        """,
        (reservation_date, reservation_time)
    )

    result = cursor.fetchone()

    conn.close()

    return result is not None

def get_reservation(booking_id):
    conn = sqlite3.connect("reservations.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM reservations WHERE id = ?",
        (booking_id,)
    )

    result = cursor.fetchone()

    conn.close()

    return result