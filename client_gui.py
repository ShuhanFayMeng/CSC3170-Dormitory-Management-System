import tkinter as tk
from tkinter import messagebox, simpledialog
import requests

SERVER_URL = "http://127.0.0.1:5000"

# --------------------- 登录主界面 ---------------------
def open_main_menu():
    window = tk.Tk()
    window.title("CUHK(SZ) Dormitory Management System")
    window.geometry("400x350")

    tk.Label(window, text="Welcome!", font=("Arial", 16)).pack(pady=10)

    def open_student():
        window.destroy()
        student_login()

    def open_admin():
        window.destroy()
        admin_login()

    def open_register():
        window.destroy()
        student_register()

    tk.Button(window, text="Student Login", width=20, command=open_student).pack(pady=10)
    tk.Button(window, text="Student Register", width=20, command=open_register).pack(pady=10)
    tk.Button(window, text="Admin Login", width=20, command=open_admin).pack(pady=10)
    tk.Button(window, text="Exit", width=20, command=window.destroy).pack(pady=10)
    window.mainloop()

# --------------------- 学生注册 ---------------------
def student_register():
    win = tk.Tk()
    win.title("Student Register")
    win.geometry("400x400")

    labels = ["Name", "Gender (Male/Female)", "Major", "Tel No", "Password"]
    entries = {}
    for label in labels:
        tk.Label(win, text=label).pack()
        entry = tk.Entry(win)
        entry.pack()
        entries[label] = entry

    def do_register():
        name = entries["Name"].get()
        gender = entries["Gender (Male/Female)"].get()
        major = entries["Major"].get()
        tel_no = entries["Tel No"].get()
        password = entries["Password"].get()

        res = requests.post(f"{SERVER_URL}/student_register", json={
            "name": name,
            "gender": gender,
            "major": major,
            "tel_no": tel_no,
            "password": password
        }).json()

        if res.get("success"):
            messagebox.showinfo("Success", f"Registered!\nStudent ID: {res['student_id']}\nDorm: {res['dorm_id']}")
            win.destroy()
            open_main_menu()
        else:
            if res.get("error") == "No available dorms":
                messagebox.showwarning("Dorm Full", "Registration failed: No available dorms.")
            else:
                messagebox.showerror("Error", res.get("error"))

    tk.Button(win, text="Register", command=do_register).pack(pady=10)
    tk.Button(win, text="Back", command=lambda: [win.destroy(), open_main_menu()]).pack(pady=5)
    win.mainloop()

# --------------------- 学生登录 ---------------------
def student_login():
    win = tk.Tk()
    win.title("Student Login")
    win.geometry("400x250")

    tk.Label(win, text="Student ID").pack()
    sid_entry = tk.Entry(win)
    sid_entry.pack()
    tk.Label(win, text="Password").pack()
    pw_entry = tk.Entry(win, show="*")
    pw_entry.pack()

    def do_login():
        sid = sid_entry.get()
        pw = pw_entry.get()
        res = requests.post(f"{SERVER_URL}/student_login", json={"student_id": sid, "password": pw}).json()
        if res.get("success"):
            messagebox.showinfo("Login Success", f"Welcome {res['name']}!")
            win.destroy()
            student_menu(sid)
        else:
            messagebox.showerror("Error", res.get("error"))

    tk.Button(win, text="Login", command=do_login).pack(pady=10)
    # 返回主菜单按钮
    tk.Button(win, text="Back", command=lambda: [win.destroy(), open_main_menu()]).pack(pady=5)
    win.mainloop()

# --------------------- 学生主菜单 ---------------------
def student_menu(student_id):
    win = tk.Tk()
    win.title("Student Menu")
    win.geometry("400x400")

    def view_dorm():
        res = requests.post(f"{SERVER_URL}/get_dorm_info", json={"student_id": student_id}).json()
        dorm = res["dorm"]
        room_info = f"Dorm: {dorm['dorm_id']} (Building {dorm['building_no']})\nRoommates: {', '.join(res['roommates'])}"
        messagebox.showinfo("Dorm Info", room_info)

    def submit_maintenance():
        desc = simpledialog.askstring("Maintenance", "Describe the issue:")
        if not desc:
            return
        res = requests.post(f"{SERVER_URL}/get_dorm_info", json={"student_id": student_id}).json()
        dorm_id = res["dorm"]["dorm_id"]
        requests.post(f"{SERVER_URL}/submit_maintenance", json={
            "student_id": student_id,
            "dorm_id": dorm_id,
            "description": desc
        })
        messagebox.showinfo("Success", "Maintenance request submitted!")

    def submit_adjustment():
        new_dorm = simpledialog.askstring("Adjustment", "Enter requested dorm ID:")
        if not new_dorm:
            return

        # 直接提交新宿舍申请（后端会自动查当前宿舍）
        res = requests.post(f"{SERVER_URL}/submit_adjustment", json={
            "student_id": student_id,
            "requested_dorm": new_dorm
        }).json()

        # 根据后端返回结果提示
        if res.get("success"):
            messagebox.showinfo("Success", res["message"])
        else:
            error = res.get("error", "Unknown error")
            if error == "Requested dorm does not exist.":
                messagebox.showwarning("Invalid Dorm", "Application failed: The requested dorm does not exist.")
            elif error == "Requested dorm is full.":
                messagebox.showwarning("Dorm Full", "Application failed: The requested dorm is full.")
            elif error == "Same dorm cannot be requested.":
                messagebox.showwarning("Invalid Request", "You cannot request your current dorm.")
            else:
                messagebox.showerror("Error", error)


    def view_fee():
        res = requests.post(f"{SERVER_URL}/get_my_dorm_fee", json={"student_id": student_id}).json()
        if not res:
            messagebox.showinfo("Utility Fee", "No fee records found.")
            return
        msg = "\n".join([
            f"Fee: ${f.get('fee', 'N/A')}, Status: {f.get('paid_status', 'N/A')}"
            for f in res
        ])
        messagebox.showinfo("Utility Fee", msg)

    def update_info():
        # 子窗口，两个按钮分别更新手机号或密码
        sub = tk.Toplevel(win)
        sub.title("Update Info")
        sub.geometry("300x200")

        def update_tel():
            new_tel = simpledialog.askstring("Update Tel", "Enter new phone number:")
            if new_tel:
                resp = requests.post(f"{SERVER_URL}/update_student_info", json={
                    "student_id": student_id,
                    "tel_no": new_tel
                }).json()
                if resp.get("success"):
                    messagebox.showinfo("Success", "Phone number updated successfully!")
                else:
                    messagebox.showerror("Error", resp.get("error"))

        def update_password():
            new_pw = simpledialog.askstring("Update Password", "Enter new password:", show="*")
            if new_pw:
                resp = requests.post(f"{SERVER_URL}/update_student_info", json={
                    "student_id": student_id,
                    "password": new_pw
                }).json()
                if resp.get("success"):
                    messagebox.showinfo("Success", "Password updated successfully!")
                else:
                    messagebox.showerror("Error", resp.get("error"))

        tk.Button(sub, text="Update Tel", width=20, command=update_tel).pack(pady=10)
        tk.Button(sub, text="Update Password", width=20, command=update_password).pack(pady=10)
        tk.Button(sub, text="Close", width=20, command=sub.destroy).pack(pady=5)

    tk.Button(win, text="View Dorm Info", width=25, command=view_dorm).pack(pady=5)
    tk.Button(win, text="Submit Maintenance Request", width=25, command=submit_maintenance).pack(pady=5)
    tk.Button(win, text="Submit Adjustment Request", width=25, command=submit_adjustment).pack(pady=5)
    tk.Button(win, text="View Utility Fee", width=25, command=view_fee).pack(pady=5)
    tk.Button(win, text="Update My Info", width=25, command=update_info).pack(pady=5)
    tk.Button(win, text="Logout", width=25, command=lambda: [win.destroy(), open_main_menu()]).pack(pady=10)

    win.mainloop()


# --------------------- 管理员登录 ---------------------
def admin_login():
    win = tk.Tk()
    win.title("Admin Login")
    win.geometry("400x250")

    tk.Label(win, text="Admin ID").pack()
    aid_entry = tk.Entry(win)
    aid_entry.pack()
    tk.Label(win, text="Password").pack()
    pw_entry = tk.Entry(win, show="*")
    pw_entry.pack()

    def do_login():
        aid = aid_entry.get()
        pw = pw_entry.get()
        res = requests.post(f"{SERVER_URL}/admin_login", json={"admin_id": aid, "password": pw}).json()
        if res.get("success"):
            messagebox.showinfo("Login Success", "Welcome Admin!")
            win.destroy()
            admin_menu(aid)
        else:
            messagebox.showerror("Error", res.get("error"))

    tk.Button(win, text="Login", command=do_login).pack(pady=10)
    # 返回主菜单按钮
    tk.Button(win, text="Back", command=lambda: [win.destroy(), open_main_menu()]).pack(pady=5)
    win.mainloop()

# --------------------- 管理员菜单 ---------------------
def admin_menu(admin_id):
    win = tk.Tk()
    win.title("Admin Menu")
    win.geometry("400x400")

    def view_dorms():
        dorms = requests.get(f"{SERVER_URL}/get_all_dorms").json()
    
        # 新建窗口
        win = tk.Toplevel()
        win.title("All Dormitories")
        win.geometry("500x400")  # 固定窗口大小，可以上下滚动
    
        # 创建 Canvas 和 Scrollbar
        canvas = tk.Canvas(win)
        scrollbar = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 添加宿舍信息
        for d in dorms:
            info = f"Dorm ID: {d['dorm_id']}\n" \
                   f"Building: {d['building_no']}\n" \
                   f"Beds: {d['bed_count']}\n" \
                   f"Vacant: {d['vacant_beds']}\n" \
                   f"Fee: {d['fee']}\n" \
                   f"Paid Status: {d['paid_status']}\n" \
                   f"{'-'*40}"
            label = tk.Label(scrollable_frame, text=info, justify="left", anchor="w")
            label.pack(fill="x", padx=10, pady=5)


    def manage_adjustments():
        reqs = requests.get(f"{SERVER_URL}/get_adjustments").json()
        for r in reqs:
            student_id = r["student_id"]
            requested_dorm = r["requested_dorm"]

            # --- 额外请求学生当前宿舍信息 ---
            res = requests.post(f"{SERVER_URL}/get_dorm_info", json={"student_id": student_id}).json()
            if not res.get("success"):
                messagebox.showwarning("Error", f"Cannot get current dorm info for student {student_id}.")
                continue
            current_dorm = res["dorm"]["dorm_id"]        
            choice = messagebox.askquestion(
                "Adjustment Request",
                f"Student {r['student_id']} wants to move to {r['requested_dorm']} (Current: {current_dorm}). Approve?"
            )
            status = "Approved" if choice == "yes" else "Rejected"
            res = requests.post(f"{SERVER_URL}/update_adjustment", json={
                "request_id": r["request_id"],
                "status": status
            }).json()

            if res.get("success"):
                if status == "Approved":
                    messagebox.showinfo("Success", f"Adjustment for {r['student_id']} approved successfully!")
                else:
                    messagebox.showinfo("Rejected", f"Adjustment for {r['student_id']} rejected.")
            else:
                error = res.get("error", "Unknown error")
                if "full" in error.lower():
                    messagebox.showwarning("Dorm Full", f" {r['requested_dorm']} is full, adjustment failed.")
                elif "exist" in error.lower():
                    messagebox.showwarning("Invalid Dorm", f" {r['requested_dorm']} does not exist, adjustment failed.")
                else:
                    messagebox.showerror("Error", error)


    def manage_maintenance():
        reqs = requests.get(f"{SERVER_URL}/get_maintenance").json()
        for r in reqs:
            choice = messagebox.askquestion("Maintenance Request", f"{r['description']} from {r['dorm_id']}. Mark as Done?")
            if choice == "yes":
                requests.post(f"{SERVER_URL}/update_maintenance", json={"request_id": r["request_id"], "status": "Done"})

    def update_admin_pw():
        old_pw = simpledialog.askstring("Change Password", "Enter old password:", show="*")
        new_pw = simpledialog.askstring("Change Password", "Enter new password:", show="*")
        res = requests.post(f"{SERVER_URL}/update_admin_password", json={
            "admin_id": admin_id,
            "old_password": old_pw,
            "new_password": new_pw
        }).json()
        if res.get("success"):
            messagebox.showinfo("Success", "Password updated successfully!")
        else:
            messagebox.showerror("Error", res.get("error"))

    tk.Button(win, text="View Dorm Status", width=25, command=view_dorms).pack(pady=5)
    tk.Button(win, text="Manage Adjustment Requests", width=25, command=manage_adjustments).pack(pady=5)
    tk.Button(win, text="Manage Maintenance Requests", width=25, command=manage_maintenance).pack(pady=5)
    tk.Button(win, text="Change My Password", width=25, command=update_admin_pw).pack(pady=5)
    tk.Button(win, text="Logout", width=25, command=lambda: [win.destroy(), open_main_menu()]).pack(pady=10)

    win.mainloop()

# --------------------- 程序入口 ---------------------
if __name__ == "__main__":
    open_main_menu()
