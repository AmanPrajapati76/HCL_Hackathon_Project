from fastapi import FastAPI
from database import get_connection, create_table
from datetime import datetime, timedelta
import random

app = FastAPI()

# Create table
create_table()

# ---------- INSERT LARGE DUMMY DATA (75 records) ----------
def insert_dummy():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM medicines")
    if cursor.fetchone()[0] == 0:

        names = ["Paracetamol", "Crocin", "Ibuprofen", "Amoxicillin", "Vitamin D", "Insulin", "Cough Syrup"]
        categories = ["Tablet", "Capsule", "Syrup", "Injection", "Cream"]
        suppliers = ["ABC Pharma", "XYZ Pharma", "MediCorp", "HealWell", "CarePlus"]

        data = []

        for i in range(75):
            name = random.choice(names) + f" {i}"
            category = random.choice(categories)
            supplier = random.choice(suppliers)

            quantity = random.randint(0, 50)
            price = random.randint(5, 500)
            reorder = random.randint(5, 20)

            # Mix of expired, near expiry, normal
            days_offset = random.randint(-50, 100)
            expiry = (datetime.today() + timedelta(days=days_offset)).strftime("%Y-%m-%d")

            data.append((name, category, supplier, quantity, price, expiry, reorder))

        cursor.executemany("""
        INSERT INTO medicines (name, category, supplier, quantity, price, expiry_date, reorder_level)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, data)

        conn.commit()

    conn.close()

# Call once
insert_dummy()

# ---------- STATUS LOGIC ----------
def get_status(med):
    today = datetime.today().date()
    expiry = datetime.strptime(med["expiry_date"], "%Y-%m-%d").date()

    # Priority logic
    if expiry < today:
        return "Expired"
    elif expiry <= today + timedelta(days=30):
        return "Near Expiry"
    elif med["quantity"] == 0:
        return "Out of Stock"
    elif med["quantity"] < med["reorder_level"]:
        return "Low Stock"
    else:
        return "Normal"

# ---------- HOME ROUTE ----------
@app.get("/")
def home():
    return {"message": "Medicine Inventory API Running 🚀"}

# ---------- GET ALL ----------
@app.get("/medicines")
def get_all():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM medicines").fetchall()

    result = []
    for r in rows:
        m = dict(r)
        m["status"] = get_status(m)
        result.append(m)

    conn.close()
    return result

# ---------- ADD ----------
@app.post("/add")
def add(med: dict):
    conn = get_connection()
    conn.execute("""
    INSERT INTO medicines (name, category, supplier, quantity, price, expiry_date, reorder_level)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        med["name"],
        med["category"],
        med["supplier"],
        med["quantity"],
        med["price"],
        med["expiry_date"],
        med["reorder_level"]
    ))
    conn.commit()
    conn.close()

    return {"message": "Medicine Added Successfully"}

# ---------- DELETE ----------
@app.delete("/delete/{id}")
def delete(id: int):
    conn = get_connection()
    conn.execute("DELETE FROM medicines WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return {"message": "Deleted Successfully"}

# ---------- UPDATE ----------
@app.put("/update/{id}")
def update(id: int, med: dict):
    conn = get_connection()
    conn.execute("""
    UPDATE medicines
    SET name=?, category=?, supplier=?, quantity=?, price=?, expiry_date=?, reorder_level=?
    WHERE id=?
    """, (
        med["name"],
        med["category"],
        med["supplier"],
        med["quantity"],
        med["price"],
        med["expiry_date"],
        med["reorder_level"],
        id
    ))
    conn.commit()
    conn.close()

    return {"message": "Updated Successfully"}