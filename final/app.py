import sqlite3
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

DATABASE = 'employee.db'

def get_db():
    """เชื่อมต่อกับฐานข้อมูล SQLite"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_bookings_table():
    """ตรวจสอบเชื่อมต่อกับฐานข้อมูล SQLite"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='bookings'")
    if cursor.fetchone():
        print("✅ Database Connected: employee.db (bookings table found)")
    else:
        print("⚠️ Warning: bookings table not found in employee.db")
    conn.close()

init_bookings_table()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/bookings', methods=['GET'])
def get_bookings():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT b.booking_id, e.full_name as organizer, r.room_name as room, 
               b.booking_date as date, b.start_time, b.end_time, b.purpose as description
        FROM bookings b
        LEFT JOIN employees e ON b.employee_id = e.employee_id
        LEFT JOIN rooms r ON b.room_id = r.room_id
        ORDER BY b.booking_date, b.start_time
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    data = [{
        '_id': str(row['booking_id']),
        'room': row['room'] or 'ไม่ระบุ',
        'organizer': row['organizer'] or 'ไม่ระบุ',
        'date': row['date'],
        'start_time': row['start_time'],
        'end_time': row['end_time'],
        'description': row['description'] or ''
    } for row in rows]
    
    return jsonify(data)

@app.route('/api/bookings', methods=['POST'])
def add_booking():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    
    # ค้นหา employee ID จากชื่อ หรือใช้ ID แรก
    cursor.execute('SELECT employee_id FROM employees WHERE full_name = ? LIMIT 1', (data.get('organizer', ''),))
    emp = cursor.fetchone()
    employee_id = emp['employee_id'] if emp else 1
    
    # ค้นหา room ID จากชื่อ หรือใช้ ID แรก
    cursor.execute('SELECT room_id FROM rooms WHERE room_name = ? LIMIT 1', (data.get('room', ''),))
    rm = cursor.fetchone()
    room_id = rm['room_id'] if rm else 1
    
    cursor.execute('''
        INSERT INTO bookings (employee_id, room_id, booking_date, start_time, end_time, purpose)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        employee_id,
        room_id,
        data['date'],
        data['start_time'],
        data['end_time'],
        data.get('description', '')
    ))
    conn.commit()
    conn.close()
    return jsonify({"msg": "บันทึกการจองเรียบร้อย"})

@app.route('/api/bookings/<id>', methods=['PUT'])
def update_booking(id):
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    
    # ค้นหา employee ID จากชื่อ
    cursor.execute('SELECT employee_id FROM employees WHERE full_name = ? LIMIT 1', (data.get('organizer', ''),))
    emp = cursor.fetchone()
    employee_id = emp['employee_id'] if emp else 1
    
    # ค้นหา room ID จากชื่อ
    cursor.execute('SELECT room_id FROM rooms WHERE room_name = ? LIMIT 1', (data.get('room', ''),))
    rm = cursor.fetchone()
    room_id = rm['room_id'] if rm else 1
    
    cursor.execute('''
        UPDATE bookings
        SET employee_id = ?, room_id = ?, booking_date = ?, start_time = ?, end_time = ?, purpose = ?
        WHERE booking_id = ?
    ''', (
        employee_id,
        room_id,
        data['date'],
        data['start_time'],
        data['end_time'],
        data.get('description', ''),
        int(id)
    ))
    conn.commit()
    conn.close()
    return jsonify({"msg": "อัปเดตการจองเรียบร้อย"})

@app.route('/api/bookings/<id>', methods=['DELETE'])
def delete_booking(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM bookings WHERE booking_id = ?', (int(id),))
    conn.commit()
    conn.close()
    return jsonify({"msg": "ลบการจองเรียบร้อย"})

if __name__ == '__main__':
    print("🚀 Server พร้อมทำงานที่ http://127.0.0.1:3000")
    app.run(port=3000, debug=True)
