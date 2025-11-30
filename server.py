from flask import Flask, request, jsonify
import sqlite3
import hashlib
import random

app = Flask(__name__)
DB_FILE = "dorm.db"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def query_db(query, args=(), one=False):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(query, args)
    rv = cur.fetchall()
    conn.commit()
    conn.close()
    return (rv[0] if rv else None) if one else rv

# ---------------------- 学生端接口 ----------------------
@app.route("/student_register", methods=["POST"])
def student_register():
    data = request.json
    name = data["name"]
    gender = data["gender"]
    major = data["major"]
    tel_no = data["tel_no"]
    password = data["password"]

    # ---------- 性别校验 -----------
    if gender not in ["Male", "Female"]:
        return jsonify({"success": False, "error": "Gender must be Male or Female"})

    # --- 为学生随机分配一个有空位的宿舍 ---
    dorms = query_db("SELECT dorm_id, vacant_beds FROM Dormitory_Information WHERE vacant_beds > 0")
    if not dorms:
        return jsonify({"success": False, "error": "No available dorms"})

    chosen_dorm = random.choice(dorms)
    dorm_id = chosen_dorm["dorm_id"]

    # --- 生成新学号 ---
    last_student = query_db("SELECT student_id FROM Student_Information ORDER BY student_id DESC LIMIT 1", one=True)
    new_id = str(int(last_student["student_id"]) + 1) if last_student else "25000"

    # --- 插入新学生信息 ---
    hashed_pw = hash_password(password)
    query_db('''
        INSERT INTO Student_Information (student_id, name, gender, tel_no, major, dorm_id, password_hash)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (new_id, name, gender, tel_no, major, dorm_id, hashed_pw))

    # --- 更新宿舍空位 ---
    query_db("UPDATE Dormitory_Information SET vacant_beds = vacant_beds - 1 WHERE dorm_id = ?", (dorm_id,))

    return jsonify({"success": True, "message": "Student registered successfully!", "student_id": new_id, "dorm_id": dorm_id})

@app.route("/student_login", methods=["POST"])
def student_login():
    data = request.json
    sid, pw = data["student_id"], data["password"]
    hashed = hash_password(pw)
    student = query_db("SELECT * FROM Student_Information WHERE student_id=? AND password_hash=?", (sid, hashed), one=True)
    if student:
        return jsonify({"success": True, "name": student["name"]})
    return jsonify({"success": False, "error": "Invalid ID or password"})

@app.route("/get_dorm_info", methods=["POST"])
def get_dorm_info():
    sid = request.json["student_id"]
    student = query_db("SELECT dorm_id FROM Student_Information WHERE student_id=?", (sid,), one=True)
    if not student:
        return jsonify({"error": "Student not found"})
    dorm_id = student["dorm_id"]

    dorm = query_db("SELECT * FROM Dormitory_Information WHERE dorm_id=?", (dorm_id,), one=True)
    roommates = query_db("SELECT name FROM Student_Information WHERE dorm_id=?", (dorm_id,))
    roommate_names = [r["name"] for r in roommates]
    return jsonify({
        "success": True,
        "dorm": dict(dorm),
        "roommates": roommate_names
    })

@app.route("/submit_maintenance", methods=["POST"])
def submit_maintenance():
    data = request.json
    query_db('''
        INSERT INTO Maintenance_Request (student_id, dorm_id, description, status)
        VALUES (?, ?, ?, 'Pending')
    ''', (data["student_id"], data["dorm_id"], data["description"]))
    return jsonify({"success": True, "message": "Maintenance request submitted!"})

@app.route("/submit_adjustment", methods=["POST"])
def submit_adjustment():
    data = request.json
    student_id = data["student_id"]
    requested_dorm = data["requested_dorm"]

    # --- 从学生信息表查当前宿舍 ---
    student = query_db("SELECT dorm_id FROM Student_Information WHERE student_id = ?", (student_id,), one=True)
    if not student:
        return jsonify({"success": False, "error": "Student not found."})

    current_dorm = student["dorm_id"]

    # --- 检查是否调到相同宿舍 ---
    if requested_dorm == current_dorm:
        return jsonify({"success": False, "error": "Same dorm cannot be requested."})

    # --- 检查申请的宿舍是否存在 ---
    dorm = query_db("SELECT * FROM Dormitory_Information WHERE dorm_id = ?", (requested_dorm,), one=True)
    if not dorm:
        return jsonify({"success": False, "error": "Requested dorm does not exist."})
    # --- 检查宿舍是否有空位 ---
    if dorm["vacant_beds"] <= 0:
        return jsonify({"success": False, "error": "Requested dorm is full."})        
    
    query_db('''
        INSERT INTO Adjustment_Request (student_id, requested_dorm, status)
        VALUES (?, ?, 'Pending')
    ''', (student_id, requested_dorm))
    
    return jsonify({"success": True, "message": "Adjustment request submitted!"})

@app.route("/get_my_dorm_fee", methods=["POST"])
def get_my_dorm_fee():
    sid = request.json["student_id"]
    dorm = query_db("SELECT dorm_id FROM Student_Information WHERE student_id=?", (sid,), one=True)
    if not dorm:
        return jsonify({"success": False, "error": "Student not found"})

    dorm_id = dorm["dorm_id"]
    fee_info = query_db(
        "SELECT fee, paid_status FROM Dormitory_Information WHERE dorm_id=?",
        (dorm_id,),
        one=True
    )

    if not fee_info:
        return jsonify({"success": False, "error": "Dormitory not found"})

    return jsonify([dict(fee_info)])


@app.route("/update_student_info", methods=["POST"])
def update_student_info():
    data = request.json
    sid = data.get("student_id")
    tel_no = data.get("tel_no")
    password = data.get("password")

    if not sid:
        return jsonify({"success": False, "error": "Missing student_id"})

    updated = False

    if tel_no:
        query_db("UPDATE Student_Information SET tel_no=? WHERE student_id=?", (tel_no, sid))
        updated = True

    if password:
        hashed_pw = hash_password(password)
        query_db("UPDATE Student_Information SET password_hash=? WHERE student_id=?", (hashed_pw, sid))
        updated = True

    if not updated:
        return jsonify({"success": False, "error": "No update data provided"})

    return jsonify({"success": True, "message": "Student info updated successfully"})

# ---------------------- 管理员端接口 ----------------------

@app.route("/admin_login", methods=["POST"])
def admin_login():
    data = request.json
    aid, pw = data["admin_id"], data["password"]
    hashed = hash_password(pw)
    admin = query_db("SELECT * FROM Administrator WHERE admin_id=? AND password_hash=?", (aid, hashed), one=True)
    if admin:
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "Invalid admin credentials"})

@app.route("/get_all_dorms", methods=["GET"])
def get_all_dorms():
    conn = sqlite3.connect("dorm.db")
    c = conn.cursor()
    c.execute("SELECT dorm_id, building_no, bed_count, vacant_beds, fee, paid_status FROM Dormitory_Information")
    dorms = [{"dorm_id": d[0], "building_no": d[1], "bed_count": d[2], "vacant_beds": d[3],"fee":d[4], "paid_status":d[5]} for d in c.fetchall()]
    conn.close()
    return jsonify(dorms)

@app.route("/get_adjustments", methods=["GET"])
def get_adjustments():
    reqs = query_db("SELECT * FROM Adjustment_Request WHERE status='Pending'")
    return jsonify([dict(r) for r in reqs])

@app.route("/update_adjustment", methods=["POST"])
def update_adjustment():
    data = request.json
    status = data["status"]
    request_id = data["request_id"]

    # 获取请求信息
    adj_req = query_db("SELECT * FROM Adjustment_Request WHERE request_id=?", (request_id,), one=True)
    if not adj_req:
        return jsonify({"success": False, "error": "Adjustment request not found"})

    student_id = adj_req["student_id"]
    requested_dorm = adj_req["requested_dorm"]

    # 现在我们需要查询学生的当前宿舍
    student = query_db("SELECT dorm_id FROM Student_Information WHERE student_id=?", (student_id,), one=True)
    if not student:
        return jsonify({"success": False, "error": "Student not found."})
    current_dorm = student["dorm_id"]

    # 如果管理员同意，需要先检查目标宿舍空位
    if status == "Approved":
        dorm = query_db("SELECT vacant_beds FROM Dormitory_Information WHERE dorm_id=?", (requested_dorm,), one=True)
        if not dorm:
            return jsonify({"success": False, "error": "Requested dorm does not exist."})
        if dorm["vacant_beds"] <= 0:
            # 如果宿舍已满，拒绝操作
            query_db("UPDATE Adjustment_Request SET status='Rejected' WHERE request_id=?", (request_id,))
            return jsonify({"success": False, "error": "Requested dorm is full, adjustment failed."})

        # --- 宿舍未满，可以执行调整 ---
        query_db("UPDATE Dormitory_Information SET vacant_beds = vacant_beds + 1 WHERE dorm_id=?", (current_dorm,))
        query_db("UPDATE Dormitory_Information SET vacant_beds = vacant_beds - 1 WHERE dorm_id=?", (requested_dorm,))
        query_db("UPDATE Student_Information SET dorm_id=? WHERE student_id=?", (requested_dorm, student_id))

    #  更新调整请求状态
    query_db("UPDATE Adjustment_Request SET status=? WHERE request_id=?", (status, request_id))

    return jsonify({"success": True})


@app.route("/get_maintenance", methods=["GET"])
def get_maintenance():
    reqs = query_db("SELECT * FROM Maintenance_Request WHERE status='Pending'")
    return jsonify([dict(r) for r in reqs])

@app.route("/update_maintenance", methods=["POST"])
def update_maintenance():
    data = request.json
    query_db("UPDATE Maintenance_Request SET status=? WHERE request_id=?", (data["status"], data["request_id"]))
    return jsonify({"success": True})

@app.route("/update_admin_password", methods=["POST"])
def update_admin_password():
    data = request.json
    aid = data["admin_id"]
    old_pw = data["old_password"]
    new_pw = data["new_password"]

    # 验证旧密码
    admin = query_db("SELECT * FROM Administrator WHERE admin_id=?", (aid,), one=True)
    if not admin:
        return jsonify({"success": False, "error": "Admin not found"})

    if admin["password_hash"] != hash_password(old_pw):
        return jsonify({"success": False, "error": "Old password incorrect"})

    # 更新新密码
    new_hash = hash_password(new_pw)
    query_db("UPDATE Administrator SET password_hash=? WHERE admin_id=?", (new_hash, aid))
    return jsonify({"success": True, "message": "Password updated successfully"})

if __name__ == "__main__":
    print("🚀 Server running on http://127.0.0.1:5000/")
    app.run(debug=True)
