import sqlite3
import hashlib
import random

DB_FILE = "dorm.db"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def create_tables(conn):
    cursor = conn.cursor()

    # ---------- Dormitory Table ----------
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Dormitory_Information (
        dorm_id TEXT PRIMARY KEY,
        building_no TEXT,
        room_no TEXT,
        floor_no INTEGER,
        bed_count INTEGER,
        vacant_beds INTEGER,
        fee REAL,
        paid_status TEXT
    )
    ''')

    # ---------- Student Table ----------
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Student_Information (
        student_id TEXT PRIMARY KEY,
        name TEXT,
        gender TEXT,
        tel_no TEXT,
        major TEXT,
        dorm_id TEXT,
        password_hash TEXT,
        FOREIGN KEY(dorm_id) REFERENCES Dormitory_Information(dorm_id)
    )
    ''')

    # ---------- Administrator Table ----------
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Administrator (
        admin_id TEXT PRIMARY KEY,
        name TEXT,
        password_hash TEXT
    )
    ''')

    # ---------- Maintenance Table ----------
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Maintenance_Request (
        request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        dorm_id TEXT,
        description TEXT,
        status TEXT,
        FOREIGN KEY(student_id) REFERENCES Student_Information(student_id),
        FOREIGN KEY(dorm_id) REFERENCES Dormitory_Information(dorm_id)
    )
    ''')

    # ---------- Adjustment Request Table ----------
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Adjustment_Request (
        request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        requested_dorm TEXT,
        status TEXT,
        FOREIGN KEY(student_id) REFERENCES Student_Information(student_id)
    )
    ''')
    conn.commit()

def populate_data(conn):
    cursor = conn.cursor()

    # ---------- Dormitories ----------
    dorms = []
    buildings = ['A', 'B']  # building numbers
    floors = range(1, 3)     # 每栋楼2层
    rooms_per_floor = range(1, 5)  # 每层4间房

    for b in buildings:
        for floor in floors:
            for room in rooms_per_floor:
                room_no = f"{floor:01d}{room:02d}"  # 101, 102, 203...
                dorm_id = f"{b}{room_no}"
                fee = round(random.uniform(20, 80), 2)
                paid_status = random.choice(["Paid", "Unpaid"])
                bed_count = 4
                vacant_beds = 4
                dorms.append((dorm_id, b, room_no, floor, bed_count, vacant_beds, fee, paid_status))

    cursor.executemany('''
    INSERT OR IGNORE INTO Dormitory_Information
    (dorm_id, building_no, room_no, floor_no, bed_count, vacant_beds, fee, paid_status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', dorms)

    # ---------- Students ----------
    male_names = [
        "James Anderson", "Michael Brown", "William Carter", "David Davis", "Joseph Evans",
        "Daniel Foster", "Matthew Green", "Andrew Harris", "Christopher Hill", "Joshua Johnson",
        "Ryan King", "Benjamin Lewis", "Nathan Martin", "Samuel Miller", "Jacob Nelson",
        "Anthony Parker", "Justin Phillips", "Alexander Reed", "Charles Robinson", "Thomas Scott",
        "Aaron Stewart", "Kevin Turner", "Brandon Walker", "Ethan White", "Nicholas Young",
        " Dylan Wilson", "Luke Moore", "Gabriel Taylor", "Jack Thomas", "Owen Garcia", "Caleb Martinez"
    ]

    female_names = [
        "Emily Adams", "Olivia Baker", "Sophia Bennett", "Ava Brooks", "Isabella Campbell",
        "Mia Cooper", "Charlotte Diaz", "Amelia Edwards", "Harper Fisher", "Evelyn Garcia",
        "Abigail Hall", "Ella Hughes", "Grace Jenkins", "Lily Kelly", "Scarlett Lee",
        "Chloe Mitchell", "Madison Murphy", "Natalie Peterson", "Victoria Price", "Hannah Richardson",
        "Zoe Roberts", "Layla Rogers", "Nora Simmons", "Audrey Thompson", "Lucy Ward",
        "Stella Wright", "Violet Barnes", "Claire Coleman", "Skylar Cruz", "Lillian Flores", "Addison Gray"
    ]

    majors = [
        "Computer Science", "Electrical Engineering", "Mechanical Engineering",
        "Civil Engineering", "Business Administration", "Economics",
        "Psychology", "Biotechnology", "Environmental Science", "Data Science"
    ]

    tel_numbers = [
        "00659990", "00802008", "01278578", "04823815", "05956066", "06451477", "06824716",
        "07169325", "07931111", "08132482", "08144694", "08712456", "09099210", "09455776",
        "09962921", "10109931", "10966668", "11824532", "11942544", "12135879", "12166281",
        "12827752", "14135073", "14305074", "15327593", "16547911", "16572648", "17005520",
        "17126685", "17974302", "18220085", "18517892", "18877718", "19263645", "19613118",
        "20010649", "20144194", "20814761", "21055447", "21324026", "22090137", "22401397",
        "22790616", "22944985", "23310186", "24127133", "24245009", "24620193", "24731258",
        "24977253", "25199876", "25863214", "26214579", "26873412", "27019834", "27564321", 
        "27891230", "28234567", "28976543", "29321456", "29876543", "30012345"
    ]

    passwords = [
        "a123456", "KqveF3q80t", "yZydkP7ip", "U1vd8cEA", "F43MTfR", "2sDqE7", "m9TGHkL", "a8P2yq",
        "R7p6nKx", "g3SDe1", "t6YpQwZ", "L9r2Hj", "b7VxQ4", "X2mP8w", "h5KqRt1", "n8A4yZ",
        "W3pL6v", "z7Gq2M", "D1vK8e", "s9TqY4", "P6r2bW", "c8M5kQ", "J4q2N9a", "u7Vh3R",
        "E2mP6t", "y1Fq8L", "B9r3pK", "v6TqZ2", "H5m2xQ", "o8R4pN", "C3t7kL", "q9Wm1P",
        "M6r2yA", "f7Lq3T", "Z4p8nK", "e2Hq9V", "N5m1rT", "w8P2qL", "G3v7aK", "i9Tq4M",
        "S6p2nR", "l7Fq1Y", "O2m8kP", "r5Vq3T", "T9p1bL", "k6R2yQ", "Y4m7nA", "d8Qp3L",
        "ji48tggbq", "kq2wmx5z", "p9v6r3n0", "s4y1b8c7", "u7e2h5j6", "w3q8z0x9", "a5n4m2l1",
        "c0v9t8r7", "e6y5u4i3", "g2h1j0k9", "m8n7b6v5", "o4p3q2r1", "q0w9e8r7", "t6y5u4i3"
    ]

    students = []
    dorm_vacancy = {d[0]: d[5] for d in dorms}  # dorm_id -> vacant_beds

    # 组合男女生名单
    all_students = [(name, "Male") for name in male_names] + [(name, "Female") for name in female_names]

    sid_start = 25000
    for i, (name, gender) in enumerate(all_students):
        sid = str(sid_start + i)
        tel_no = tel_numbers[i]
        password_plain = passwords[i]
        password_hash = hash_password(password_plain)
        major = random.choice(majors)

        # 找一个有空位的宿舍
        available_dorms = [d for d, v in dorm_vacancy.items() if v > 0]
        if not available_dorms:
            print("⚠️ 宿舍已满，无法分配更多学生")
            break
        dorm_id = random.choice(available_dorms)
        dorm_vacancy[dorm_id] -= 1

        students.append((sid, name, gender, tel_no, major, dorm_id, password_hash))

    # 插入学生信息
    cursor.executemany('''
    INSERT OR IGNORE INTO Student_Information
    (student_id, name, gender, tel_no, major, dorm_id, password_hash)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', students)

    updates = [(v, d) for d, v in dorm_vacancy.items()]  # [(vacant_beds, dorm_id), ...]

    cursor.executemany(
        "UPDATE Dormitory_Information SET vacant_beds=? WHERE dorm_id=?",
        updates
    )
    
    # ---------- Administrators ----------
    admin_id = "admin01"
    admin_name = "Admin"
    admin_pass = hash_password("admin123")
    cursor.execute('''
    INSERT OR IGNORE INTO Administrator (admin_id, name, password_hash)
    VALUES (?, ?, ?)
    ''', (admin_id, admin_name, admin_pass))

    admin_id = "admin02"
    admin_name = "Lisa admin"
    admin_pass = hash_password("admin123")
    cursor.execute('''
    INSERT OR IGNORE INTO Administrator (admin_id, name, password_hash)
    VALUES (?, ?, ?)
    ''', (admin_id, admin_name, admin_pass))

    conn.commit()
    print("Database populated with test data successfully!")
if __name__ == "__main__":
    conn = sqlite3.connect(DB_FILE)
    create_tables(conn)
    populate_data(conn)
    conn.close()
