
import sqlite3
import os
import shutil

DB_PATH = "instance/skincare.db"

# Backup database
if os.path.exists(DB_PATH):
    shutil.copy2(
        DB_PATH,
        "instance/skincare_backup_before_dermatologists.db"
    )
    print("Database backup created.")

# Dermatologist records
dermatologists = [
    (
        "Dr. Prratyush More",
        "Dermatologist",
        "Vasant Vihar, Thane West",
        "9004726407"
    ),
    (
        "Dr. Aditi Bhagat",
        "Dermatologist",
        "Kapurbawdi, Thane West",
        "8767361092"
    ),
    (
        "Dr. Vrutika Shah",
        "Dermatologist",
        "Naupada, Thane West",
        "9321839231"
    )
]

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

try:
    cursor.execute("DELETE FROM dermatologists")

    cursor.executemany("""
        INSERT INTO dermatologists
        (name, qualification, location, contact)
        VALUES (?, ?, ?, ?)
    """, dermatologists)

    conn.commit()

    print("\nDermatologist database updated successfully!")
    print("Total doctors added: 3")

    cursor.execute("""
        SELECT name, qualification, location, contact
        FROM dermatologists
    """)

    for doctor in cursor.fetchall():
        print("\nName:", doctor[0])
        print("Qualification:", doctor[1])
        print("Location:", doctor[2])
        print("Contact:", doctor[3])

except sqlite3.Error as e:
    conn.rollback()
    print("Database error:", e)

finally:
    conn.close()
