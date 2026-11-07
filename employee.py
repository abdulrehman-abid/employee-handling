from db import  get_cursor

from datetime import datetime



class Employee:
    def __init__(self, name, CNIC):
        self.name = name
        self.CNIC = CNIC

    def check_cnic(self):
        with get_cursor() as cursor:
            cursor.execute("SELECT name FROM employees WHERE CNIC=%s LIMIT 1", (self.CNIC,))
            data = cursor.fetchone()
        if data is None:
            return "None"
        return data[0]  

    def calculate_salary(self, rate):
        with get_cursor() as cursor:
            cursor.execute("SELECT SUM(hours_worked) FROM employees WHERE cnic=%s", (self.CNIC,))
            total = cursor.fetchone()[0] or 0
        return f"Salary: {total} hrs x {rate} = {total*rate}"
    def __repr__(self):
        return f"Employee(name={self.name}, CNIC={self.CNIC})"

    def log_hours(self, hours):
        name = self.check_cnic()
        now = datetime.now().strftime("%Y-%m-%d")
        if name == "None":
            return f"CNIC {self.CNIC} not registered"
        with get_cursor(commit=True) as cursor:
            cursor.execute(
                "INSERT INTO employees(name, cnic, work_date, hours_worked) VALUES(%s,%s,%s,%s)",
                (name, self.CNIC, now, hours)
            )
        return f"Logged {hours} hours for {name} (CNIC: {self.CNIC}) on {now}"

    def get_hours_worked(self):
        name = self.check_cnic()
        if name == "None":
            return f"CNIC {self.CNIC} not registered"
        with get_cursor() as cursor:
            cursor.execute("SELECT work_date, hours_worked FROM employees WHERE cnic=%s ORDER BY work_date", (self.CNIC,))
            raw_data = cursor.fetchall()
        if not raw_data:
            return "No hours found"
        return "<br>".join([f"Date: {r[0]} | Hours: {r[1]}" for r in raw_data])
