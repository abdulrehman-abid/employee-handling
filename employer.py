from db import  get_cursor
from datetime import datetime


class admin:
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

    def register_employee(self):
        
        name = self.check_cnic()
        if name != "None":
            return f"CNIC {self.CNIC} is already registered"
        now = datetime.now().strftime("%Y-%m-%d")
        sql = """
        INSERT INTO employees(name, cnic, work_date, hours_worked )
        VALUES(%s, %s, %s, 0)
        """
        values = (self.name, self.CNIC, now)
        with get_cursor(commit=True) as cursor:
            cursor.execute(sql, values)
        
        return f"{self.name} is registered successfully"

    def delete_employee(self):
        name = self.check_cnic()
        if name == "None":
            return f"CNIC {self.CNIC} not registered"
        with get_cursor(commit=True) as cursor:
            cursor.execute("DELETE FROM employees WHERE CNIC=%s", (self.CNIC,))
            
        return f"CNIC {self.CNIC} deleted successfully"

    def employee_fetchall(self):
        sql = """
            SELECT cnic, name, SUM(hours_worked) as total 
            FROM employees GROUP BY cnic, name
        """
        with get_cursor() as cursor:
            cursor.execute(sql)
            data = cursor.fetchall()

        if not data:
            return "<p>No employee found</p>"

        rows_html = "".join(
            f"<tr>"
            f"<td>{row[0]}</td>"
            f"<td>{row[1]}</td>"
            f"<td>{row[2]}</td>"
            f"<td>{row[3]:.1f} hrs</td>"
            f"</tr>"
            for row in data
        )

        return f"""
        <table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse; font-family: sans-serif;">
            <thead style="background-color: #f2f2f2; text-align: left;">
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>CNIC</th>
                    <th>Total unpaid hours</th>
                </tr>
            </thead>
            <tbody>
                {rows_html}
            </tbody>
        </table>
    """

    def salary_payment(self, rate):
        with get_cursor(commit=True) as cursor:
            cursor.execute("SELECT SUM(hours_worked) FROM employees WHERE cnic=%s", (self.CNIC,))
            total = cursor.fetchone()[0] or 0
            if total == 0:
                return "No unpaid hours"
            salary = total * int(rate)
            # After payment, delete work rows but keep 1 register row with 0 hours
            cursor.execute("DELETE FROM employees WHERE cnic=%s AND hours_worked > 0", (self.CNIC,))
        return f"Paid {total} hrs x {rate} = {salary}"