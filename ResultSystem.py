import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import hashlib

class ResultProcessingSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Result Processing System")
        self.root.geometry("1000x700")
        
        self.db = Database()
        self.current_user = None
        self.user_type = None
        
        self.create_login_screen()
    
    def create_login_screen(self):
        self.clear_screen()
        
        # Login Frame
        login_frame = ttk.Frame(self.root, padding="30")
        login_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        ttk.Label(login_frame, text="Result Processing System", font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=2, pady=20)
        
        ttk.Label(login_frame, text="Username:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.username_entry = ttk.Entry(login_frame, width=25)
        self.username_entry.grid(row=1, column=1, pady=5, padx=10)
        
        ttk.Label(login_frame, text="Password:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(login_frame, width=25, show="*")
        self.password_entry.grid(row=2, column=1, pady=5, padx=10)
        
        # User Type
        ttk.Label(login_frame, text="Login As:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.user_type_var = tk.StringVar(value="student")
        ttk.Radiobutton(login_frame, text="Student", variable=self.user_type_var, value="student").grid(row=3, column=1, sticky=tk.W)
        ttk.Radiobutton(login_frame, text="Admin", variable=self.user_type_var, value="admin").grid(row=4, column=1, sticky=tk.W)
        
        # Buttons
        ttk.Button(login_frame, text="Login", command=self.login).grid(row=5, column=0, columnspan=2, pady=20)
        # ttk.Button(login_frame, text="Register Student", command=self.show_student_registration).grid(row=6, column=0, columnspan=2, pady=5)
        
        self.username_entry.focus()
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        user_type = self.user_type_var.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
        
        hashed_password = self.hash_password(password)
        
        if user_type == "admin":
                admin = self.db.authenticate_admin(username, hashed_password)
                if admin:
                    self.current_user = admin
                    self.user_type = "admin"
                    self.show_admin_dashboard()
                else:
                    messagebox.showerror("Error", "Invalid admin credentials")
        else:
            user = self.db.authenticate_student(username, hashed_password)
            if user:
                self.current_user = user
                self.user_type = "student"
                self.show_student_dashboard()
            else:
                messagebox.showerror("Error", "Invalid student credentials")
    
    def show_student_registration(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Student Registration", font=('Arial', 16, 'bold')).pack(pady=20)
        
        reg_frame = ttk.Frame(self.root, padding="20")
        reg_frame.pack()
        
        fields = [
            ("Student Name:", "name"),
            ("Roll Number:", "roll"),
            ("Username:", "username"), 
            ("Password:", "password"),
            ("Department:", "dept"),
            ("Session:", "session"),
            ("Email:", "email")
        ]
        
        self.reg_entries = {}
        
        for i, (label, key) in enumerate(fields):
            ttk.Label(reg_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=8)
            if label == "Department:":
                dept_combo = ttk.Combobox(reg_frame, width=25)
                dept_combo.grid(row=i, column=1, pady=8, padx=10)
                dept_combo['values'] = ['CSE', 'EEE', 'BBA', 'MBA', 'CE']
                self.reg_entries[key] = dept_combo
            else:
                entry = ttk.Entry(reg_frame, width=25, show="*" if "password" in label else "")
                entry.grid(row=i, column=1, pady=8, padx=10)
                self.reg_entries[key] = entry
        
        ttk.Button(reg_frame, text="Register", command=self.register_student).grid(row=len(fields), column=0, pady=20, padx=5)
        ttk.Button(reg_frame, text="Back to Login", command=self.create_login_screen).grid(row=len(fields), column=1, pady=20, padx=5)
    
    def register_student(self):
        try:
            name = self.reg_entries['name'].get()
            roll = self.reg_entries['roll'].get()
            username = self.reg_entries['username'].get()
            password = self.reg_entries['password'].get()
            dept = self.reg_entries['dept'].get()
            session = self.reg_entries['session'].get()
            email = self.reg_entries['email'].get()
            
            if not all([name, roll, username, password, dept, session]):
                messagebox.showerror("Error", "Please fill all required fields")
                return
            
            hashed_password = self.hash_password(password)
            
            if self.db.register_student(name, roll, username, hashed_password, dept, session, email):
                messagebox.showinfo("Success", "Registration successful! Please login.")
                for entry in self.reg_entries.values():
                    if isinstance(entry, ttk.Entry):
                       entry.delete(0, tk.END)
                    elif isinstance(entry, ttk.Combobox):
                       entry.set('')
                self.reg_entries['name'].focus()
            else:
                messagebox.showerror("Error", "Username or roll number already exists")
                
        except Exception as e:
            messagebox.showerror("Error", f"Registration failed: {str(e)}")
    def manage_students(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Manage Students", font=('Arial', 14, 'bold')).pack(pady=10)
        
        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=10)
        
        # Row 1 - Main operations
        ttk.Button(control_frame, text="Add Single Student", command=self.show_student_registration).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(control_frame, text="Bulk Student Entry", command=self.bulk_student_entry).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(control_frame, text="View All Students", command=self.show_all_students).grid(row=0, column=2, padx=5, pady=5)
        
        # Row 2 - Delete operations
        ttk.Button(control_frame, text="Delete Session Data", command=self.delete_session_students, style='Danger.TButton').grid(row=1, column=0, padx=5, pady=5)
        ttk.Button(control_frame, text="Delete Specific Student", command=self.delete_specific_student, style='Danger.TButton').grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(control_frame, text="Back to Dashboard", command=self.show_admin_dashboard).grid(row=1, column=2, padx=5, pady=5)


    def bulk_student_entry(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Bulk Student Entry", font=('Arial', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(self.root, padding="20")
        form_frame.pack()
        
        # Batch configuration
        ttk.Label(form_frame, text="Department:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.bulk_dept_var = tk.StringVar()
        dept_combo = ttk.Combobox(form_frame, textvariable=self.bulk_dept_var, values=['CSE', 'EEE', 'BBA', 'MBA', 'CE'], width=20)
        dept_combo.grid(row=0, column=1, pady=5, padx=10)
        
        ttk.Label(form_frame, text="Session:").grid(row=0, column=2, sticky=tk.W, pady=5)
        self.bulk_session_var = tk.StringVar()
        session_entry = ttk.Entry(form_frame, textvariable=self.bulk_session_var, width=20)
        session_entry.grid(row=0, column=3, pady=5, padx=10)
        
        ttk.Label(form_frame, text="Starting Roll:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.starting_roll_var = tk.StringVar()
        starting_roll_entry = ttk.Entry(form_frame, textvariable=self.starting_roll_var, width=20)
        starting_roll_entry.grid(row=1, column=1, pady=5, padx=10)
        
        # Single student entry
        entry_frame = ttk.LabelFrame(form_frame, text="Add Student", padding="10")
        entry_frame.grid(row=2, column=0, columnspan=4, pady=10, sticky=tk.W+tk.E)
        
        ttk.Label(entry_frame, text="Roll Number:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.student_roll_entry = ttk.Entry(entry_frame, width=15)
        self.student_roll_entry.grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(entry_frame, text="Name:").grid(row=0, column=2, sticky=tk.W, pady=5)
        self.student_name_entry = ttk.Entry(entry_frame, width=20)
        self.student_name_entry.grid(row=0, column=3, pady=5, padx=5)
        
        ttk.Label(entry_frame, text="Username:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.student_username_entry = ttk.Entry(entry_frame, width=15)
        self.student_username_entry.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(entry_frame, text="Password:").grid(row=1, column=2, sticky=tk.W, pady=5)
        self.student_password_entry = ttk.Entry(entry_frame, width=15, show="*")
        self.student_password_entry.grid(row=1, column=3, pady=5, padx=5)
        
        ttk.Label(entry_frame, text="Email:").grid(row=1, column=4, sticky=tk.W, pady=5)
        self.student_email_entry = ttk.Entry(entry_frame, width=20)
        self.student_email_entry.grid(row=1, column=5, pady=5, padx=5)
        
        ttk.Button(entry_frame, text="Auto Roll", command=self.generate_auto_roll).grid(row=0, column=6, padx=5)
        ttk.Button(entry_frame, text="Add to List", command=self.add_to_student_list).grid(row=1, column=6, padx=5)
        
        # Students list display
        list_frame = ttk.Frame(self.root)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('Roll No', 'Name', 'Username', 'Password', 'Email')
        self.student_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=120)
        
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=vsb.set)
        
        self.student_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Control buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Save All Students", command=self.save_bulk_students).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear List", command=self.clear_student_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Back", command=self.manage_students).pack(side=tk.LEFT, padx=5)
        
        # Store temporary students
        self.temp_students = []
        self.roll_counter = 1

    def generate_auto_roll(self):
        dept = self.bulk_dept_var.get()
        session = self.bulk_session_var.get()
        starting_roll = self.starting_roll_var.get()
        
        if not all([dept, session, starting_roll]):
            messagebox.showerror("Error", "Please set department, session and starting roll first")
            return
        
        # Simple increment from starting roll
        try:
            base_number = int(starting_roll)
            auto_roll = str(base_number + self.roll_counter - 1)
        except ValueError:
            # If not a pure number, append counter
            auto_roll = f"{starting_roll}{self.roll_counter:02d}"
        
        self.student_roll_entry.delete(0, tk.END)
        self.student_roll_entry.insert(0, auto_roll)
        self.roll_counter += 1

    def add_to_student_list(self):
        try:
            roll = self.student_roll_entry.get()
            name = self.student_name_entry.get()
            username = self.student_username_entry.get()
            password = self.student_password_entry.get()
            email = self.student_email_entry.get()
            
            if not all([roll, name, username, password]):
                messagebox.showerror("Error", "Please fill all required fields")
                return
            
            # Check if roll already in temp list
            for student in self.temp_students:
                if student['roll'] == roll:
                    messagebox.showerror("Error", "Roll number already in list")
                    return
            
            # Add to temporary list
            student_data = {
                'roll': roll,
                'name': name,
                'username': username,
                'password': password,
                'email': email,
                'dept': self.bulk_dept_var.get(),
                'session': self.bulk_session_var.get()
            }
            
            self.temp_students.append(student_data)
            
            # Add to treeview (show masked password)
            masked_password = "•" * 8
            self.student_tree.insert('', 'end', values=(
                roll, name, username, masked_password, email
            ))
            
            # Clear entry fields for next student
            self.student_name_entry.delete(0, tk.END)
            self.student_username_entry.delete(0, tk.END)
            self.student_password_entry.delete(0, tk.END)
            self.student_email_entry.delete(0, tk.END)
            
            # Auto-generate next roll if auto mode is on
            if self.starting_roll_var.get():
                self.generate_auto_roll()
            else:
                self.student_roll_entry.delete(0, tk.END)
            
            self.student_name_entry.focus()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}")

    def save_bulk_students(self):
        if not self.temp_students:
            messagebox.showerror("Error", "No students to save")
            return
        
        success_count = 0
        for student in self.temp_students:
            hashed_password = self.hash_password(student['password'])
            if self.db.register_student(
                student['name'], student['roll'], student['username'],
                hashed_password, student['dept'], student['session'], student['email']
            ):
                success_count += 1
        
        messagebox.showinfo("Success", f"Saved {success_count} out of {len(self.temp_students)} students successfully!")
        self.temp_students = []
        self.student_tree.delete(*self.student_tree.get_children())
        self.roll_counter = 1

    def clear_student_list(self):
        self.temp_students = []
        self.student_tree.delete(*self.student_tree.get_children())
        self.roll_counter = 1


    def show_student_dashboard(self):
        self.clear_screen()
        
        # Header
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(header_frame, text=f"Welcome, {self.current_user[1]}", font=('Arial', 14, 'bold')).pack(side=tk.LEFT)
        ttk.Button(header_frame, text="Logout", command=self.create_login_screen).pack(side=tk.RIGHT)
        
        # Student Info
        info_frame = ttk.LabelFrame(self.root, text="Student Information", padding="15")
        info_frame.pack(fill=tk.X, padx=20, pady=10)
        
        info_text = f"Roll Number: {self.current_user[2]} | Department: {self.current_user[5]} | Session: {self.current_user[6]}"
        ttk.Label(info_frame, text=info_text, font=('Arial', 10)).pack()
        
        # Semester Selection
        select_frame = ttk.Frame(self.root)
        select_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(select_frame, text="Select Semester:").pack(side=tk.LEFT, padx=5)
        self.semester_var = tk.StringVar(value="1")
        semester_combo = ttk.Combobox(select_frame, textvariable=self.semester_var, values=[str(i) for i in range(1, 9)], width=15, state="readonly")
        semester_combo.pack(side=tk.LEFT, padx=5)
        ttk.Button(select_frame, text="View Result", command=self.view_semester_result).pack(side=tk.LEFT, padx=10)
        ttk.Button(select_frame, text="View CGPA", command=self.show_cgpa).pack(side=tk.LEFT, padx=5)
        
        # Results Treeview
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('Course Code', 'Course Name', 'Credit', 'Assignment', 'Class Test', 'Midterm', 'Final', 'Total', 'Grade', 'Grade Point')
        self.result_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.result_tree.heading(col, text=col)
            self.result_tree.column(col, width=80 if col != 'Course Name' else 150)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.result_tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.result_tree.xview)
        self.result_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.result_tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # GPA Label
        self.gpa_label = ttk.Label(self.root, text="", font=('Arial', 12, 'bold'))
        self.gpa_label.pack(pady=10)
    def show_all_students(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="All Students", font=('Arial', 14, 'bold')).pack(pady=10)
        
        # Treeview for students
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('ID', 'Name', 'Roll No', 'Department', 'Session', 'Email', 'Username')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Populate data
        cursor = self.db.conn.cursor()
        cursor.execute('''
            SELECT student_id, student_name, roll_number, department, session, email, username 
            FROM students 
            ORDER BY roll_number
        ''')
        
        for student in cursor.fetchall():
            tree.insert('', 'end', values=student)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Back button
        ttk.Button(self.root, text="Back", command=self.manage_students).pack(pady=10)
    def calculate_grade(self, total_marks):
        if total_marks >= 80: return 'A+', 4.0
        elif total_marks >= 75: return 'A', 3.75
        elif total_marks >= 70: return 'A-', 3.5
        elif total_marks >= 65: return 'B+', 3.25
        elif total_marks >= 60: return 'B', 3.0
        elif total_marks >= 55: return 'B-', 2.75
        elif total_marks >= 50: return 'C+', 2.5
        elif total_marks >= 45: return 'C', 2.25
        elif total_marks >= 40: return 'D', 2.0
        else: return 'F', 0.0
    
    def view_semester_result(self):
        semester = int(self.semester_var.get())
        student_id = self.current_user[0]
        
        results = self.db.get_student_results(student_id, semester)
        
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)
        
        total_credit_points = 0
        total_credits = 0
        
        for result in results:
            self.result_tree.insert('', 'end', values=result)
            credit_hours = result[2]
            grade_point = result[9]
            
            if grade_point > 0:
                total_credit_points += credit_hours * grade_point
                total_credits += credit_hours
        
        if total_credits > 0:
            gpa = total_credit_points / total_credits
            self.gpa_label.config(text=f"Semester {semester} GPA: {gpa:.2f}")
        else:
            self.gpa_label.config(text=f"No results found for Semester {semester}")
    
    def show_cgpa(self):
        student_id = self.current_user[0]
        cgpa_data = self.db.calculate_cgpa(student_id)
        
        if cgpa_data:
            cgpa, total_credits, semesters = cgpa_data
            messagebox.showinfo("CGPA Report", 
                              f"CGPA: {cgpa:.2f}\n"
                              f"Total Credits Completed: {total_credits}\n"
                              f"Semesters Completed: {semesters}")
        else:
            messagebox.showinfo("CGPA Report", "No results found to calculate CGPA")
    
    def show_admin_dashboard(self):
        self.clear_screen()
        
        # Header
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(header_frame, text="Admin Dashboard", font=('Arial', 14, 'bold')).pack(side=tk.LEFT)
        ttk.Button(header_frame, text="Logout", command=self.create_login_screen).pack(side=tk.RIGHT)
        
        # Control Buttons
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill=tk.X, padx=20, pady=20)
        
        buttons = [
            ("Manage Students", self.manage_students),
            ("Manage Admins", self.manage_admins),
            ("Add Results", self.add_results),
            ("Add Bulk Results", self.bulk_result_entry),
            ("View All Results", self.view_all_results),
            ("Add Course", self.add_course),
            ("Generate Reports", self.generate_reports)
        ]
        
        for i, (text, command) in enumerate(buttons):
            ttk.Button(control_frame, text=text, command=command, width=15).grid(row=0, column=i, padx=10, pady=10)
    
    def manage_admins(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Admin Management", font=('Arial', 14, 'bold')).pack(pady=10)
        
        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=10)
        
        ttk.Button(control_frame, text="Add New Admin", command=self.add_new_admin).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="View All Admins", command=self.view_all_admins).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Back", command=self.show_admin_dashboard).pack(side=tk.LEFT, padx=5)

    def add_new_admin(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Add New Admin", font=('Arial', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(self.root, padding="20")
        form_frame.pack()
        
        fields = [
            ("Full Name:", "full_name"),
            ("Username:", "username"),
            ("Password:", "password"),
            ("Email:", "email")
        ]
        
        self.admin_entries = {}
        
        for i, (label, key) in enumerate(fields):
            ttk.Label(form_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=8)
            entry = ttk.Entry(form_frame, width=25, show="*" if "password" in label else "")
            entry.grid(row=i, column=1, pady=8, padx=10)
            self.admin_entries[key] = entry
        
        ttk.Button(form_frame, text="Create Admin", command=self.save_new_admin).grid(row=len(fields), column=0, pady=20, padx=5)
        ttk.Button(form_frame, text="Back", command=self.manage_admins).grid(row=len(fields), column=1, pady=20, padx=5)

    def save_new_admin(self):
        try:
            full_name = self.admin_entries['full_name'].get()
            username = self.admin_entries['username'].get()
            password = self.admin_entries['password'].get()
            email = self.admin_entries['email'].get()
            
            if not all([full_name, username, password]):
                messagebox.showerror("Error", "Please fill all required fields")
                return
            
            hashed_password = self.hash_password(password)
            
            if self.db.add_admin(username, hashed_password, full_name, email):
                messagebox.showinfo("Success", "Admin created successfully!")
                self.manage_admins()
            else:
                messagebox.showerror("Error", "Username already exists!")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create admin: {str(e)}")

    def view_all_admins(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="All Administrators", font=('Arial', 14, 'bold')).pack(pady=10)
        
        # Create a frame for the list with buttons
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X)
        
        headers = ['ID', 'Username', 'Full Name', 'Email', 'Created At', '']
        for i, header in enumerate(headers):
            ttk.Label(header_frame, text=header, font=('Arial', 10, 'bold')).grid(row=0, column=i, padx=5, pady=5, sticky=tk.W)
        
        # Scrollable frame for admin list
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        admins = self.db.get_all_admins()
        
        for i, admin in enumerate(admins):
            row_frame = ttk.Frame(scrollable_frame)
            row_frame.pack(fill=tk.X, pady=2)
            
            for j, value in enumerate(admin):
                ttk.Label(row_frame, text=str(value)).grid(row=0, column=j, padx=5, sticky=tk.W)
            
            # Add delete button if not current user
            if admin[0] != self.current_user[0]:
                delete_btn = ttk.Button(row_frame, text="Delete", 
                                    command=lambda aid=admin[0], aname=admin[1]: self.delete_admin_confirmation(aid, aname))
                delete_btn.grid(row=0, column=len(admin), padx=5)
            else:
                ttk.Label(row_frame, text="Current User", foreground="green").grid(row=0, column=len(admin), padx=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        ttk.Button(self.root, text="Back", command=self.manage_admins).pack(pady=10)

    def delete_admin_confirmation(self, admin_id, admin_username):
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete admin:\n\nUsername: {admin_username}\n\nThis action cannot be undone!",
            icon='warning'
        )
        
        if confirm:
            success, message = self.db.delete_admin(admin_id, self.current_user[0])
            if success:
                messagebox.showinfo("Success", message)
                self.view_all_admins()  # Refresh the list
            else:
                messagebox.showerror("Error", message)
    

    def add_results(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Add Student Results", font=('Arial', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(self.root, padding="20")
        form_frame.pack()
        
        fields = [
            ("Roll Number:", "roll"),
            ("Course Code:", "course_code"),
            ("Semester:", "semester"),
            ("Assignment Marks:", "assignment"),
            ("Class Test Marks:", "class_test"),
            ("Midterm Marks:", "midterm"),
            ("Final Marks:", "final")
        ]
        
        self.result_entries = {}
        
        for i, (label, key) in enumerate(fields):
            ttk.Label(form_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=8)
            entry = ttk.Entry(form_frame, width=25)
            entry.grid(row=i, column=1, pady=8, padx=10)
            self.result_entries[key] = entry
        
        ttk.Button(form_frame, text="Save Result", command=self.save_result).grid(row=len(fields), column=0, pady=20, padx=5)
        ttk.Button(form_frame, text="Back", command=self.show_admin_dashboard).grid(row=len(fields), column=1, pady=20, padx=5)
     
    def bulk_result_entry(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Bulk Result Entry", font=('Arial', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(self.root, padding="20")
        form_frame.pack()
        
        # Course selection
        ttk.Label(form_frame, text="Course:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.course_var = tk.StringVar()
        course_combo = ttk.Combobox(form_frame, textvariable=self.course_var, width=25)
        course_combo.grid(row=0, column=1, pady=5, padx=10)
        
        # Get available courses
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT course_code FROM courses")
        course_combo['values'] = [row[0] for row in cursor.fetchall()]
        
        ttk.Label(form_frame, text="Semester:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.semester_var = tk.StringVar()
        semester_combo = ttk.Combobox(form_frame, textvariable=self.semester_var, values=[str(i) for i in range(1, 9)], width=25)
        semester_combo.grid(row=1, column=1, pady=5, padx=10)
        
        ttk.Label(form_frame, text="Department:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.dept_var = tk.StringVar()
        dept_combo = ttk.Combobox(form_frame, textvariable=self.dept_var, values=['CSE', 'EEE', 'BBA', 'MBA', 'CE'], width=25)
        dept_combo.grid(row=2, column=1, pady=5, padx=10)
        
        # Entry fields for single student
        entry_frame = ttk.LabelFrame(form_frame, text="Add Student Result", padding="10")
        entry_frame.grid(row=3, column=0, columnspan=2, pady=10, sticky=tk.W+tk.E)
        
        ttk.Label(entry_frame, text="Roll Number:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.roll_entry = ttk.Entry(entry_frame, width=20)
        self.roll_entry.grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(entry_frame, text="Assignment:").grid(row=0, column=2, sticky=tk.W, pady=5)
        self.assignment_entry = ttk.Entry(entry_frame, width=10)
        self.assignment_entry.grid(row=0, column=3, pady=5, padx=5)
        
        ttk.Label(entry_frame, text="Class Test:").grid(row=0, column=4, sticky=tk.W, pady=5)
        self.class_test_entry = ttk.Entry(entry_frame, width=10)
        self.class_test_entry.grid(row=0, column=5, pady=5, padx=5)
        
        ttk.Label(entry_frame, text="Midterm:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.midterm_entry = ttk.Entry(entry_frame, width=10)
        self.midterm_entry.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(entry_frame, text="Final:").grid(row=1, column=2, sticky=tk.W, pady=5)
        self.final_entry = ttk.Entry(entry_frame, width=10)
        self.final_entry.grid(row=1, column=3, pady=5, padx=5)
        
        ttk.Button(entry_frame, text="Add to List", command=self.add_to_result_list).grid(row=1, column=4, columnspan=2, pady=10, padx=5)
        
        # Results list display
        list_frame = ttk.Frame(self.root)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('Roll No', 'Assignment', 'Class Test', 'Midterm', 'Final', 'Total', 'Grade')
        self.bulk_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.bulk_tree.heading(col, text=col)
            self.bulk_tree.column(col, width=100)
        
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.bulk_tree.yview)
        self.bulk_tree.configure(yscrollcommand=vsb.set)
        
        self.bulk_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Control buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Update All Results", command=self.save_bulk_results).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear List", command=self.clear_result_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Back", command=self.show_admin_dashboard).pack(side=tk.LEFT, padx=5)
        
        # Store temporary results
        self.temp_results = []

    def add_to_result_list(self):
        try:
            roll = self.roll_entry.get()
            assignment = float(self.assignment_entry.get() or 0)
            class_test = float(self.class_test_entry.get() or 0)
            midterm = float(self.midterm_entry.get() or 0)
            final = float(self.final_entry.get() or 0)
            
            if not roll:
                messagebox.showerror("Error", "Please enter roll number")
                return
            
            total_marks = assignment + class_test + midterm + final
            grade, grade_point = self.calculate_grade(total_marks)
            
            # Add to temporary list
            result_data = {
                'roll': roll,
                'assignment': assignment,
                'class_test': class_test,
                'midterm': midterm,
                'final': final,
                'total': total_marks,
                'grade': grade,
                'grade_point': grade_point
            }
            
            self.temp_results.append(result_data)
            
            # Add to treeview
            self.bulk_tree.insert('', 'end', values=(
                roll, assignment, class_test, midterm, final, total_marks, grade
            ))
            
            # Clear entry fields for next student
            self.roll_entry.delete(0, tk.END)
            self.assignment_entry.delete(0, tk.END)
            self.class_test_entry.delete(0, tk.END)
            self.midterm_entry.delete(0, tk.END)
            self.final_entry.delete(0, tk.END)
            self.roll_entry.focus()
            
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")

    def save_bulk_results(self):
        if not self.temp_results:
            messagebox.showerror("Error", "No results to save")
            return
        
        course_code = self.course_var.get()
        semester = self.semester_var.get()
        
        if not course_code or not semester:
            messagebox.showerror("Error", "Please select course and semester")
            return
        
        success_count = 0
        for result in self.temp_results:
            if self.db.add_student_result(
                result['roll'], course_code, int(semester),
                result['assignment'], result['class_test'], 
                result['midterm'], result['final'],
                result['total'], result['grade'], result['grade_point']
            ):
                success_count += 1
        
        messagebox.showinfo("Success", f"Saved {success_count} out of {len(self.temp_results)} results successfully!")
        self.temp_results = []
        self.bulk_tree.delete(*self.bulk_tree.get_children())

    def clear_result_list(self):
        self.temp_results = []
        self.bulk_tree.delete(*self.bulk_tree.get_children())
    
    def save_result(self):
        try:
            roll = self.result_entries['roll'].get()
            course_code = self.result_entries['course_code'].get()
            semester = int(self.result_entries['semester'].get())
            assignment = float(self.result_entries['assignment'].get() or 0)
            class_test = float(self.result_entries['class_test'].get() or 0)
            midterm = float(self.result_entries['midterm'].get() or 0)
            final = float(self.result_entries['final'].get() or 0)
            
            total_marks = assignment + class_test + midterm + final
            grade, grade_point = self.calculate_grade(total_marks)
            
            if self.db.add_student_result(roll, course_code, semester, assignment, class_test, midterm, final, total_marks, grade, grade_point):
                messagebox.showinfo("Success", "Result added successfully!")
                self.result_entries['course_code'].delete(0, tk.END)
                self.result_entries['semester'].delete(0, tk.END)
                self.result_entries['assignment'].delete(0, tk.END)
                self.result_entries['class_test'].delete(0, tk.END)
                self.result_entries['midterm'].delete(0, tk.END)
                self.result_entries['final'].delete(0, tk.END)
                self.result_entries['course_code'].focus()
            else:
                messagebox.showerror("Error", "Failed to add result. Check roll number and course code.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")
    
    def view_all_results(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="All Student Results", font=('Arial', 14, 'bold')).pack(pady=10)
        
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('Student', 'Roll No', 'Course', 'Semester', 'Total', 'Grade', 'GPA')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        results = self.db.get_all_results()
        for result in results:
            tree.insert('', 'end', values=result)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        
        ttk.Button(self.root, text="Back", command=self.show_admin_dashboard).pack(pady=10)
    
    def add_course(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Add New Course", font=('Arial', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(self.root, padding="20")
        form_frame.pack()
        
        fields = [
            ("Course Code:", "code"),
            ("Course Name:", "name"),
            ("Credit Hours:", "credits"),
            ("Department:", "dept"),
            ("Semester:", "semester")
        ]
        
        self.course_entries = {}
        
        for i, (label, key) in enumerate(fields):
            ttk.Label(form_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=8)
            if label == "Department:":
                dept_combo = ttk.Combobox(form_frame, width=25)
                dept_combo.grid(row=i, column=1, pady=8, padx=10)
                dept_combo['values'] = ['CSE', 'EEE', 'BBA', 'MBA', 'CE']
                self.course_entries[key] = dept_combo
            else:
                entry = ttk.Entry(form_frame, width=25)
                entry.grid(row=i, column=1, pady=8, padx=10)
                self.course_entries[key] = entry
        
        ttk.Button(form_frame, text="Save Course", command=self.save_course).grid(row=len(fields), column=0, pady=20, padx=5)
        ttk.Button(form_frame, text="Back", command=self.show_admin_dashboard).grid(row=len(fields), column=1, pady=20, padx=5)
    
    def save_course(self):
        try:
            code = self.course_entries['code'].get()
            name = self.course_entries['name'].get()
            credits = float(self.course_entries['credits'].get())
            dept = self.course_entries['dept'].get()
            semester = int(self.course_entries['semester'].get())
            
            if self.db.add_course(code, name, credits, dept, semester):
                messagebox.showinfo("Success", "Course added successfully!")
                self.course_entries['code'].delete(0, tk.END)
                self.course_entries['name'].delete(0, tk.END)
                self.course_entries['credits'].delete(0, tk.END)
                self.course_entries['dept'].set('')
                self.course_entries['semester'].delete(0, tk.END)
                self.course_entries['code'].focus()  
            else:
                messagebox.showerror("Error", "Course code already exists!")
                
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")
    
    def generate_reports(self):
        reports = self.db.generate_reports()
        report_text = f"Total Students: {reports['total_students']}\n"
        report_text += f"Total Courses: {reports['total_courses']}\n"
        report_text += f"Total Results: {reports['total_results']}\n"
        report_text += f"Average CGPA: {reports['avg_cgpa']:.2f}"
        
        messagebox.showinfo("System Reports", report_text)
    
    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def delete_session_students(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Delete Session Students", font=('Arial', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(self.root, padding="20")
        form_frame.pack()
        
        ttk.Label(form_frame, text="Session:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.delete_session_var = tk.StringVar()
        session_entry = ttk.Entry(form_frame, textvariable=self.delete_session_var, width=25)
        session_entry.grid(row=0, column=1, pady=5, padx=10)
        
        ttk.Label(form_frame, text="Department:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.delete_dept_var = tk.StringVar()
        dept_combo = ttk.Combobox(form_frame, textvariable=self.delete_dept_var, values=['CSE', 'EEE', 'BBA', 'MBA', 'CE'], width=25)
        dept_combo.grid(row=1, column=1, pady=5, padx=10)
        
        info_frame = ttk.LabelFrame(self.root, text="Warning", padding="10")
        info_frame.pack(pady=10, padx=20, fill=tk.X)
        
        warning_text = "⚠️ This will permanently delete ALL students and their results for the selected session and department!\nThis action cannot be undone!"
        ttk.Label(info_frame, text=warning_text, foreground='red', font=('Arial', 10)).pack()
        
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Delete Session Data", command=self.confirm_session_deletion, style='Danger.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Back", command=self.manage_students).pack(side=tk.LEFT, padx=5)
        
        # Create danger button style
        style = ttk.Style()
        style.configure('Danger.TButton', foreground='red')

    def confirm_session_deletion(self):
        session = self.delete_session_var.get()
        dept = self.delete_dept_var.get()
        
        if not session or not dept:
            messagebox.showerror("Error", "Please enter both session and department")
            return
        
        # Get student count for confirmation
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM students WHERE session = ? AND department = ?", (session, dept))
        student_count = cursor.fetchone()[0]
        
        if student_count == 0:
            messagebox.showinfo("Info", f"No students found for session '{session}' and department '{dept}'")
            return
        
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete ALL {student_count} students and their results?\n\nSession: {session}\nDepartment: {dept}\n\nThis action cannot be undone!",
            icon='warning'
        )
        
        if confirm:
            success = self.db.delete_session_data(session, dept)
            if success:
                messagebox.showinfo("Success", f"Deleted all data for session '{session}' and department '{dept}'")
                self.manage_students()
            else:
                messagebox.showerror("Error", "Failed to delete session data")

    def delete_specific_student(self):
        self.clear_screen()
        
        ttk.Label(self.root, text="Delete Specific Student", font=('Arial', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(self.root, padding="20")
        form_frame.pack()
        
        ttk.Label(form_frame, text="Roll Number:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.delete_roll_var = tk.StringVar()
        roll_entry = ttk.Entry(form_frame, textvariable=self.delete_roll_var, width=25)
        roll_entry.grid(row=0, column=1, pady=5, padx=10)
        
        ttk.Button(form_frame, text="Find Student", command=self.find_student_for_deletion).grid(row=0, column=2, padx=10)
        
        # Student info display
        self.student_info_label = ttk.Label(self.root, text="", font=('Arial', 10))
        self.student_info_label.pack(pady=10)
        
        info_frame = ttk.LabelFrame(self.root, text="Warning", padding="10")
        info_frame.pack(pady=10, padx=20, fill=tk.X)
        
        warning_text = "⚠️ This will permanently delete the student and all their results!\nThis action cannot be undone!"
        ttk.Label(info_frame, text=warning_text, foreground='red', font=('Arial', 10)).pack()
        
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        self.delete_button = ttk.Button(button_frame, text="Delete Student", command=self.confirm_student_deletion, style='Danger.TButton', state='disabled')
        self.delete_button.pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Back", command=self.manage_students).pack(side=tk.LEFT, padx=5)

    def find_student_for_deletion(self):
        roll = self.delete_roll_var.get()
        
        if not roll:
            messagebox.showerror("Error", "Please enter a roll number")
            return
        
        cursor = self.db.conn.cursor()
        cursor.execute('''
            SELECT s.student_id, s.student_name, s.roll_number, s.department, s.session, 
                COUNT(r.result_id) as result_count
            FROM students s
            LEFT JOIN results r ON s.student_id = r.student_id
            WHERE s.roll_number = ?
            GROUP BY s.student_id
        ''', (roll,))
        
        student = cursor.fetchone()
        
        if student:
            self.current_student_to_delete = student[0]  # Store student_id
            info_text = f"Found: {student[1]} (Roll: {student[2]}) | Department: {student[3]} | Session: {student[4]} | Results: {student[5]}"
            self.student_info_label.config(text=info_text)
            self.delete_button.config(state='normal')
        else:
            self.student_info_label.config(text="Student not found!")
            self.delete_button.config(state='disabled')

    def confirm_student_deletion(self):
        roll = self.delete_roll_var.get()
        
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete this student and all their results?\n\nRoll: {roll}\n\nThis action cannot be undone!",
            icon='warning'
        )
        
        if confirm:
            success = self.db.delete_student_data(self.current_student_to_delete)
            if success:
                messagebox.showinfo("Success", f"Student {roll} and all their data has been deleted")
                self.manage_students()
            else:
                messagebox.showerror("Error", "Failed to delete student data")

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('university_results.db', check_same_thread=False)
        self.create_tables()
        self.insert_sample_data()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        

        # Admin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin (
                admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Students table with authentication
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                roll_number TEXT UNIQUE NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                department TEXT NOT NULL,
                session TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Courses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT UNIQUE NOT NULL,
                course_name TEXT NOT NULL,
                credit_hours REAL NOT NULL,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL
            )
        ''')
        
        # Results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS results (
                result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                semester INTEGER NOT NULL,
                assignment_marks REAL DEFAULT 0,
                class_test_marks REAL DEFAULT 0,
                midterm_marks REAL DEFAULT 0,
                final_marks REAL DEFAULT 0,
                total_marks REAL DEFAULT 0,
                grade TEXT,
                grade_point REAL DEFAULT 0,
                FOREIGN KEY (student_id) REFERENCES students (student_id),
                FOREIGN KEY (course_id) REFERENCES courses (course_id),
                UNIQUE(student_id, course_id)
            )
        ''')

        # Create default admin if none exists
        cursor.execute('SELECT COUNT(*) FROM admin')
        if cursor.fetchone()[0] == 0:
            import hashlib
            default_password = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute(
                'INSERT INTO admin (username, password, full_name, email) VALUES (?, ?, ?, ?)',
                ('admin', default_password, 'System Administrator', 'admin@university.edu')
            )


        
        self.conn.commit()
    
    def delete_admin(self, admin_id, current_admin_id):
        """
            Delete an admin account
            current_admin_id: The admin who is performing the deletion (to prevent self-deletion)
            """
        try:
                # Prevent self-deletion
                if admin_id == current_admin_id:
                    return False, "Cannot delete your own account!"
                
                cursor = self.conn.cursor()
                
                # Check if this is the last admin
                cursor.execute('SELECT COUNT(*) FROM admin')
                admin_count = cursor.fetchone()[0]
                
                if admin_count <= 1:
                    return False, "Cannot delete the last admin account!"
                
                # Delete the admin
                cursor.execute('DELETE FROM admin WHERE admin_id = ?', (admin_id,))
                self.conn.commit()
                
                return True, "Admin deleted successfully!"
        except Exception as e:
                self.conn.rollback()
                return False, f"Error deleting admin: {str(e)}"


    
    def authenticate_admin(self, username, password):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM admin WHERE username = ? AND password = ?', (username, password))
        return cursor.fetchone()

    def add_admin(self, username, password, full_name, email):
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                'INSERT INTO admin (username, password, full_name, email) VALUES (?, ?, ?, ?)',
                (username, password, full_name, email)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_all_admins(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT admin_id, username, full_name, email, created_at FROM admin')
        return cursor.fetchall()
    
    def insert_sample_data(self):
        cursor = self.conn.cursor()
        
        # Insert sample courses
        courses = [
            ('CSE101', 'Introduction to Programming', 3.0, 'CSE', 1),
            ('CSE102', 'Data Structures', 3.0, 'CSE', 2),
            ('CSE201', 'Algorithms', 3.0, 'CSE', 3),
            ('EEE101', 'Basic Electrical Circuits', 3.0, 'EEE', 1),
            ('BBA101', 'Principles of Management', 3.0, 'BBA', 1)
        ]
        
        for course in courses:
            cursor.execute('INSERT OR IGNORE INTO courses VALUES (NULL, ?, ?, ?, ?, ?)', course)
        
        # Create default admin account (no need to store in database)
        # Create a sample student if none exists
        cursor.execute('SELECT COUNT(*) FROM students')
        if cursor.fetchone()[0] == 0:
            import hashlib
            hashed_pw = hashlib.sha256("student123".encode()).hexdigest()
            cursor.execute(
                'INSERT INTO students VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)',
                ('Sample Student', 'CSE2023001', 'student1', hashed_pw, 'CSE', '2022-23', 'sample@university.edu')
            )
        
        self.conn.commit()
    
    def authenticate_student(self, username, password):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM students WHERE username = ? AND password = ?', (username, password))
        return cursor.fetchone()
    
    def register_student(self, name, roll, username, password, dept, session, email):
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                'INSERT INTO students VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)',
                (name, roll, username, password, dept, session, email)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_student_results(self, student_id, semester):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT c.course_code, c.course_name, c.credit_hours, 
                   r.assignment_marks, r.class_test_marks, r.midterm_marks, 
                   r.final_marks, r.total_marks, r.grade, r.grade_point
            FROM results r
            JOIN courses c ON r.course_id = c.course_id
            WHERE r.student_id = ? AND r.semester = ?
        ''', (student_id, semester))
        return cursor.fetchall()
    
    def calculate_cgpa(self, student_id):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT SUM(c.credit_hours * r.grade_point), SUM(c.credit_hours), COUNT(DISTINCT r.semester)
            FROM results r
            JOIN courses c ON r.course_id = c.course_id
            WHERE r.student_id = ? AND r.grade_point > 0
        ''', (student_id,))
        
        result = cursor.fetchone()
        if result[0] and result[1] > 0:
            cgpa = result[0] / result[1]
            return cgpa, result[1], result[2]
        return None
    
    def get_all_students(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT student_id, student_name, roll_number, department, session, email FROM students')
        return cursor.fetchall()
    
    def add_student_result(self, roll, course_code, semester, assignment, class_test, midterm, final, total, grade, grade_point):
        try:
            cursor = self.conn.cursor()
            
            # Get student ID
            cursor.execute('SELECT student_id FROM students WHERE roll_number = ?', (roll,))
            student = cursor.fetchone()
            if not student:
                return False
            
            # Get course ID
            cursor.execute('SELECT course_id FROM courses WHERE course_code = ?', (course_code,))
            course = cursor.fetchone()
            if not course:
                return False
            
            cursor.execute('''
                INSERT OR REPLACE INTO results 
                (student_id, course_id, semester, assignment_marks, class_test_marks, midterm_marks, final_marks, total_marks, grade, grade_point)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (student[0], course[0], semester, assignment, class_test, midterm, final, total, grade, grade_point))
            
            self.conn.commit()
            return True
        except:
            return False
    
    def get_all_results(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT s.student_name, s.roll_number, c.course_code, r.semester, r.total_marks, r.grade, r.grade_point
            FROM results r
            JOIN students s ON r.student_id = s.student_id
            JOIN courses c ON r.course_id = c.course_id
            ORDER BY s.roll_number, r.semester
        ''')
        return cursor.fetchall()
    
    def add_course(self, code, name, credits, dept, semester):
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                'INSERT INTO courses VALUES (NULL, ?, ?, ?, ?, ?)',
                (code, name, credits, dept, semester)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def generate_reports(self):
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM students')
        total_students = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM courses')
        total_courses = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM results')
        total_results = cursor.fetchone()[0]
        
        cursor.execute('''
            SELECT AVG(semester_gpa) FROM (
                SELECT r.student_id, SUM(c.credit_hours * r.grade_point) / SUM(c.credit_hours) as semester_gpa
                FROM results r
                JOIN courses c ON r.course_id = c.course_id
                WHERE r.grade_point > 0
                GROUP BY r.student_id
            )
        ''')
        avg_cgpa = cursor.fetchone()[0] or 0
        
        return {
            'total_students': total_students,
            'total_courses': total_courses,
            'total_results': total_results,
            'avg_cgpa': avg_cgpa
        }
    def delete_session_data(self, session, department):
        try:
            cursor = self.conn.cursor()
            
            # First get all student IDs for this session and department
            cursor.execute("SELECT student_id FROM students WHERE session = ? AND department = ?", (session, department))
            student_ids = [row[0] for row in cursor.fetchall()]
            
            # Delete results for these students
            if student_ids:
                placeholders = ','.join('?' for _ in student_ids)
                cursor.execute(f"DELETE FROM results WHERE student_id IN ({placeholders})", student_ids)
            
            # Delete students
            cursor.execute("DELETE FROM students WHERE session = ? AND department = ?", (session, department))
            
            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Error deleting session data: {e}")
            return False

    def delete_student_data(self, student_id):
        try:
            cursor = self.conn.cursor()
            
            # Delete student's results first
            cursor.execute("DELETE FROM results WHERE student_id = ?", (student_id,))
            
            # Delete student
            cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
            
            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Error deleting student data: {e}")
            return False
    def get_all_students(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT student_id, student_name, roll_number, department, session, email, username 
            FROM students 
            ORDER BY roll_number
        ''')
        return cursor.fetchall()


if __name__ == "__main__":
    root = tk.Tk()
    app = ResultProcessingSystem(root)
    root.mainloop()