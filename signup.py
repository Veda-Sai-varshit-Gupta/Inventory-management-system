import tkinter as tk
from tkinter import ttk, messagebox
import pymysql
import hashlib
from datetime import datetime
import re
from employees import connect_database


class DatabaseManager:
    def __init__(self):
        self.cursor = None
        self.connection = None
        self.connect_to_database()

    def connect_to_database(self):
        """Connect to MySQL database using the same connection as dashboard"""
        try:
            self.cursor, self.connection = connect_database()
            if self.cursor and self.connection:
                self.cursor.execute('USE inventory_system')
                self.create_table()
                return True
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to connect to database: {str(e)}")
            return False

    def create_table(self):
        """Create users table if it doesn't exist"""
        try:
            self.cursor.execute('''
                                CREATE TABLE IF NOT EXISTS users
                                (
                                    id
                                    INT
                                    AUTO_INCREMENT
                                    PRIMARY
                                    KEY,
                                    first_name
                                    VARCHAR
                                (
                                    50
                                ) NOT NULL,
                                    last_name VARCHAR
                                (
                                    50
                                ) NOT NULL,
                                    email VARCHAR
                                (
                                    100
                                ) UNIQUE NOT NULL,
                                    username VARCHAR
                                (
                                    50
                                ) UNIQUE NOT NULL,
                                    password VARCHAR
                                (
                                    255
                                ) NOT NULL,
                                    phone VARCHAR
                                (
                                    20
                                ),
                                    job VARCHAR
                                (
                                    20
                                ) NOT NULL,
                                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                                    )
                                ''')
            self.connection.commit()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to create table: {str(e)}")

    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()

    def register_user(self, first_name, last_name, email, username, password, phone, job):
        """Register a new user"""
        try:
            hashed_password = self.hash_password(password)
            query = '''
                    INSERT INTO users (first_name, last_name, email, username, password, phone, job)
                    VALUES (%s, %s, %s, %s, %s, %s, %s) \
                    '''
            self.cursor.execute(query, (first_name, last_name, email, username, hashed_password, phone, job))
            self.connection.commit()
            return True, "User registered successfully!"
        except pymysql.IntegrityError as e:
            error_msg = str(e)
            if 'username' in error_msg:
                return False, "Username already exists!"
            elif 'email' in error_msg:
                return False, "Email already exists!"
            else:
                return False, "Registration failed!"
        except Exception as e:
            return False, f"Error: {str(e)}"

    def authenticate_user(self, username, password):
        """Authenticate user login"""
        try:
            hashed_password = self.hash_password(password)
            query = '''
                    SELECT first_name, last_name, job
                    FROM users
                    WHERE username = %s \
                      AND password = %s \
                    '''
            self.cursor.execute(query, (username, hashed_password))
            result = self.cursor.fetchone()
            return result
        except Exception as e:
            messagebox.showerror("Database Error", f"Authentication failed: {str(e)}")
            return None

    def close_connection(self):
        """Close database connection"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
        except:
            pass


class SignupWindow:
    def __init__(self, parent, db_manager):
        self.parent = parent
        self.db_manager = db_manager
        self.window = tk.Toplevel(parent)
        self.setup_window()
        self.create_styles()
        self.create_widgets()

    def setup_window(self):
        """Configure signup window"""
        self.window.title("Sign Up - Inventory Management System")
        self.window.geometry("650x700")
        self.window.minsize(600, 650)  # Set minimum size
        self.window.resizable(True, True)  # Make window resizable
        self.window.configure(bg='#073426')

        # Center the window
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (650 // 2)
        y = (self.window.winfo_screenheight() // 2) - (700 // 2)
        self.window.geometry(f"650x700+{x}+{y}")

        # Make window modal
        self.window.transient(self.parent)
        self.window.grab_set()

    def create_styles(self):
        """Create custom styles for signup form"""
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Configure styles to match dashboard theme
        self.style.configure('Signup.TFrame', background='#073426')
        self.style.configure('SignupCard.TFrame', background='#041914', relief='solid', borderwidth=2)

        # Entry style
        self.style.configure('Signup.TEntry',
                             fieldbackground='#1e232a',
                             bordercolor='#3ac89c',
                             lightcolor='#3ac89c',
                             darkcolor='#3ac89c',
                             focuscolor='#3ac89c',
                             borderwidth=2)

        # Combobox style
        self.style.configure('Signup.TCombobox',
                             fieldbackground='#1e232a',
                             bordercolor='#3ac89c',
                             lightcolor='#3ac89c',
                             darkcolor='#3ac89c',
                             focuscolor='#3ac89c',
                             arrowcolor='#3ac89c',
                             borderwidth=2)

        # Scrollbar style
        self.style.configure('Signup.Vertical.TScrollbar',
                             background='#041914',
                             darkcolor='#041914',
                             lightcolor='#041914',
                             troughcolor='#1e232a',
                             bordercolor='#3ac89c',
                             arrowcolor='#3ac89c',
                             gripcount=0)

        # Button styles
        self.style.configure('Signup.TButton',
                             background='#3ac89c',
                             foreground='white',
                             borderwidth=0,
                             focuscolor='none',
                             padding=(20, 10))

        self.style.map('Signup.TButton',
                       background=[('active', '#2a9d8f'),
                                   ('pressed', '#238076')])

        # Cancel button style
        self.style.configure('Cancel.TButton',
                             background='#dc3545',
                             foreground='white',
                             borderwidth=0,
                             focuscolor='none',
                             padding=(20, 10))

        self.style.map('Cancel.TButton',
                       background=[('active', '#c82333'),
                                   ('pressed', '#a71e2a')])

    def create_widgets(self):
        """Create signup form widgets with scrollbar"""
        # Main container with proper alignment
        main_frame = tk.Frame(self.window, bg='#073426')
        main_frame.pack(fill='both', expand=True, padx=30, pady=20)

        # Title section (fixed at top)
        title_frame = tk.Frame(main_frame, bg='#073426')
        title_frame.pack(fill='x', pady=(0, 15))

        title_label = tk.Label(title_frame,
                               text="Create New Account",
                               bg='#073426',
                               fg='#3ac89c',
                               font=('Arial', 26, 'bold'))
        title_label.pack()

        subtitle_label = tk.Label(title_frame,
                                  text="Fill in your details to get started",
                                  bg='#073426',
                                  fg='#FFD700',
                                  font=('Arial', 11))
        subtitle_label.pack(pady=(5, 0))

        # Create scrollable frame container
        scroll_container = tk.Frame(main_frame, bg='#041914', relief='solid', bd=2)
        scroll_container.pack(fill='both', expand=True, pady=10)

        # Create canvas and scrollbar
        canvas = tk.Canvas(scroll_container, bg='#041914', highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient='vertical', command=canvas.yview,
                                  style='Signup.Vertical.TScrollbar')
        scrollable_frame = tk.Frame(canvas, bg='#041914')

        # Configure scrolling
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        # Bind mousewheel events when mouse enters canvas area
        def _bind_mousewheel(event):
            canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _unbind_mousewheel(event):
            canvas.unbind_all("<MouseWheel>")

        canvas.bind('<Enter>', _bind_mousewheel)
        canvas.bind('<Leave>', _unbind_mousewheel)

        # Handle canvas resize to update scroll region
        def _on_canvas_configure(event):
            # Update the scroll region when canvas size changes
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Update the scrollable frame width to match canvas width
            canvas.itemconfig(canvas.find_all()[0], width=canvas.winfo_width())

        canvas.bind('<Configure>', _on_canvas_configure)

        # Inner frame for proper padding inside scrollable area
        inner_frame = tk.Frame(scrollable_frame, bg='#041914')
        inner_frame.pack(fill='both', expand=True, padx=40, pady=30)

        # Create form fields in the scrollable area
        self.create_form_fields(inner_frame)

        # Buttons frame (fixed at bottom)
        buttons_frame = tk.Frame(main_frame, bg='#073426')
        buttons_frame.pack(fill='x', pady=(15, 0))

        # Cancel button
        cancel_button = tk.Button(buttons_frame,
                                  text="Cancel",
                                  bg='#dc3545',
                                  fg='white',
                                  font=('Arial', 12, 'bold'),
                                  relief='flat',
                                  padx=30,
                                  pady=10,
                                  command=self.cancel_signup)
        cancel_button.pack(side='left')

        # Create Account button
        create_button = tk.Button(buttons_frame,
                                  text="Create Account",
                                  bg='#3ac89c',
                                  fg='white',
                                  font=('Arial', 12, 'bold'),
                                  relief='flat',
                                  padx=30,
                                  pady=10,
                                  command=self.create_account)
        create_button.pack(side='right')

        # Store canvas reference for later cleanup
        self.canvas = canvas

        # Focus on first name after a brief delay to ensure widget is ready
        self.window.after(100, lambda: self.first_name_entry.focus())

    def create_form_fields(self, parent):
        """Create form fields with proper alignment"""
        # Configure grid weights for proper alignment
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)

        row = 0

        # First Name and Last Name (side by side)
        self.create_field_pair(parent, row, "First Name *", "first_name", "Last Name *", "last_name")
        row += 1

        # Email (full width)
        self.create_field_full(parent, row, "Email Address *", "email")
        row += 1

        # Phone and Username (side by side)
        self.create_field_pair(parent, row, "Phone Number", "phone", "Username *", "username")
        row += 1

        # Password and Confirm Password (side by side)
        self.create_field_pair(parent, row, "Password *", "password", "Confirm Password *", "confirm_password",
                               show="*")
        row += 1

        # Job Role (full width)
        job_frame = tk.Frame(parent, bg='#041914')
        job_frame.grid(row=row, column=0, columnspan=2, sticky='ew', pady=(15, 0), padx=(0, 0))
        job_frame.grid_columnconfigure(0, weight=1)

        job_label = tk.Label(job_frame,
                             text="Job Role *",
                             bg='#041914',
                             fg='#FFD700',
                             font=('Arial', 11, 'bold'))
        job_label.grid(row=0, column=0, sticky='w', pady=(0, 5))

        self.job_var = tk.StringVar()
        job_combo = ttk.Combobox(job_frame,
                                 textvariable=self.job_var,
                                 font=('Arial', 12),
                                 state='readonly',
                                 values=['Employee', 'Admin'])
        job_combo.grid(row=1, column=0, sticky='ew', pady=(0, 15))
        job_combo.set('Employee')  # Default selection

        # Add some extra space at the bottom for better scrolling
        spacer_frame = tk.Frame(parent, bg='#041914', height=20)
        spacer_frame.grid(row=row + 1, column=0, columnspan=2, sticky='ew')

    def create_field_pair(self, parent, row, label1, var1, label2, var2, show=None):
        """Create two fields side by side"""
        # Left field
        left_frame = tk.Frame(parent, bg='#041914')
        left_frame.grid(row=row, column=0, sticky='ew', pady=(15, 0), padx=(0, 10))
        left_frame.grid_columnconfigure(0, weight=1)

        label_left = tk.Label(left_frame,
                              text=label1,
                              bg='#041914',
                              fg='#FFD700',
                              font=('Arial', 11, 'bold'))
        label_left.grid(row=0, column=0, sticky='w', pady=(0, 5))

        setattr(self, f"{var1}_var", tk.StringVar())
        entry_left = tk.Entry(left_frame,
                              textvariable=getattr(self, f"{var1}_var"),
                              bg='#1e232a',
                              fg='white',
                              font=('Arial', 12),
                              relief='solid',
                              bd=2,
                              show=show)
        entry_left.grid(row=1, column=0, sticky='ew', pady=(0, 0), ipady=8)
        setattr(self, f"{var1}_entry", entry_left)

        # Right field
        right_frame = tk.Frame(parent, bg='#041914')
        right_frame.grid(row=row, column=1, sticky='ew', pady=(15, 0), padx=(10, 0))
        right_frame.grid_columnconfigure(0, weight=1)

        label_right = tk.Label(right_frame,
                               text=label2,
                               bg='#041914',
                               fg='#FFD700',
                               font=('Arial', 11, 'bold'))
        label_right.grid(row=0, column=0, sticky='w', pady=(0, 5))

        setattr(self, f"{var2}_var", tk.StringVar())
        entry_right = tk.Entry(right_frame,
                               textvariable=getattr(self, f"{var2}_var"),
                               bg='#1e232a',
                               fg='white',
                               font=('Arial', 12),
                               relief='solid',
                               bd=2,
                               show=show)
        entry_right.grid(row=1, column=0, sticky='ew', pady=(0, 0), ipady=8)
        setattr(self, f"{var2}_entry", entry_right)

    def create_field_full(self, parent, row, label_text, var_name, show=None):
        """Create a full-width field"""
        field_frame = tk.Frame(parent, bg='#041914')
        field_frame.grid(row=row, column=0, columnspan=2, sticky='ew', pady=(15, 0))
        field_frame.grid_columnconfigure(0, weight=1)

        label = tk.Label(field_frame,
                         text=label_text,
                         bg='#041914',
                         fg='#FFD700',
                         font=('Arial', 11, 'bold'))
        label.grid(row=0, column=0, sticky='w', pady=(0, 5))

        setattr(self, f"{var_name}_var", tk.StringVar())
        entry = tk.Entry(field_frame,
                         textvariable=getattr(self, f"{var_name}_var"),
                         bg='#1e232a',
                         fg='white',
                         font=('Arial', 12),
                         relief='solid',
                         bd=2,
                         show=show)
        entry.grid(row=1, column=0, sticky='ew', pady=(0, 0), ipady=8)
        setattr(self, f"{var_name}_entry", entry)

    def validate_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def validate_phone(self, phone):
        """Validate phone number (optional field)"""
        if not phone:  # Phone is optional
            return True
        pattern = r'^[\+]?[1-9][\d]{0,15}$'
        return re.match(pattern, phone.replace('-', '').replace(' ', '')) is not None

    def create_account(self):
        """Handle account creation"""
        # Get all form values
        first_name = self.first_name_var.get().strip()
        last_name = self.last_name_var.get().strip()
        email = self.email_var.get().strip()
        phone = self.phone_var.get().strip()
        username = self.username_var.get().strip()
        password = self.password_var.get()
        confirm_password = self.confirm_password_var.get()
        job = self.job_var.get()

        # Validation
        if not all([first_name, last_name, email, username, password, confirm_password, job]):
            messagebox.showerror("Error", "Please fill in all required fields!")
            return

        if not self.validate_email(email):
            messagebox.showerror("Error", "Please enter a valid email address!")
            return

        if phone and not self.validate_phone(phone):
            messagebox.showerror("Error", "Please enter a valid phone number!")
            return

        if len(password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters long!")
            return

        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match!")
            return

        if len(username) < 3:
            messagebox.showerror("Error", "Username must be at least 3 characters long!")
            return

        # Register user
        success, message = self.db_manager.register_user(
            first_name, last_name, email, username, password, phone, job
        )

        if success:
            messagebox.showinfo("Success", message)
            self.window.destroy()
        else:
            messagebox.showerror("Error", message)

    def cancel_signup(self):
        """Cancel signup and close window"""
        self.window.destroy()


class LoginApp:
    def __init__(self, root):
        self.root = root
        self.db_manager = DatabaseManager()
        self.setup_window()
        self.create_widgets()

    def setup_window(self):
        """Configure main window"""
        self.root.title("Login - Inventory Management System")
        self.root.geometry("500x650")
        self.root.minsize(450, 600)  # Set minimum size
        self.root.resizable(True, True)  # Make window resizable

        # Center the window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.root.winfo_screenheight() // 2) - (650 // 2)
        self.root.geometry(f"500x650+{x}+{y}")

        self.root.configure(bg='#073426')

        # Handle window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_widgets(self):
        """Create login form widgets"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#073426')
        main_frame.pack(fill='both', expand=True, padx=40, pady=40)

        # Title section
        title_frame = tk.Frame(main_frame, bg='#073426')
        title_frame.pack(fill='x', pady=(0, 30))

        title_label = tk.Label(title_frame,
                               text="Welcome Back",
                               bg='#073426',
                               fg='#3ac89c',
                               font=('Arial', 32, 'bold'))
        title_label.pack()

        subtitle_label = tk.Label(title_frame,
                                  text="Sign in to your account",
                                  bg='#073426',
                                  fg='#FFD700',
                                  font=('Arial', 14))
        subtitle_label.pack(pady=(5, 0))

        # Login card
        card_frame = tk.Frame(main_frame, bg='#041914', relief='solid', bd=2)
        card_frame.pack(fill='both', expand=True, pady=20)

        # Inner frame for proper padding
        inner_frame = tk.Frame(card_frame, bg='#041914')
        inner_frame.pack(fill='both', expand=True, padx=40, pady=40)

        # Username field
        username_label = tk.Label(inner_frame,
                                  text="Username",
                                  bg='#041914',
                                  fg='#FFD700',
                                  font=('Arial', 12, 'bold'))
        username_label.pack(anchor='w', pady=(0, 5))

        self.username_var = tk.StringVar()
        self.username_entry = tk.Entry(inner_frame,
                                       textvariable=self.username_var,
                                       bg='#1e232a',
                                       fg='white',
                                       font=('Arial', 12),
                                       relief='solid',
                                       bd=2)
        self.username_entry.pack(fill='x', pady=(0, 20), ipady=8)

        # Password field
        password_label = tk.Label(inner_frame,
                                  text="Password",
                                  bg='#041914',
                                  fg='#FFD700',
                                  font=('Arial', 12, 'bold'))
        password_label.pack(anchor='w', pady=(0, 5))

        self.password_var = tk.StringVar()
        self.password_entry = tk.Entry(inner_frame,
                                       textvariable=self.password_var,
                                       bg='#1e232a',
                                       fg='white',
                                       font=('Arial', 12),
                                       relief='solid',
                                       bd=2,
                                       show='*')
        self.password_entry.pack(fill='x', pady=(0, 10), ipady=8)

        # Remember me and Forgot password
        options_frame = tk.Frame(inner_frame, bg='#041914')
        options_frame.pack(fill='x', pady=(0, 25))

        self.remember_var = tk.BooleanVar()
        remember_check = tk.Checkbutton(options_frame,
                                        text="Remember me",
                                        variable=self.remember_var,
                                        bg='#041914',
                                        fg='white',
                                        selectcolor='#1e232a',
                                        activebackground='#041914',
                                        activeforeground='white',
                                        font=('Arial', 10))
        remember_check.pack(side='left')

        forgot_label = tk.Label(options_frame,
                                text="Forgot Password?",
                                bg='#041914',
                                fg='#3ac89c',
                                font=('Arial', 10, 'underline'),
                                cursor='hand2')
        forgot_label.pack(side='right')
        forgot_label.bind('<Button-1>', self.forgot_password)

        # Login button
        login_button = tk.Button(inner_frame,
                                 text="Sign In",
                                 bg='#3ac89c',
                                 fg='white',
                                 font=('Arial', 14, 'bold'),
                                 relief='flat',
                                 padx=30,
                                 pady=12,
                                 command=self.login)
        login_button.pack(fill='x', pady=(0, 20))

        # Divider
        divider_frame = tk.Frame(inner_frame, bg='#041914')
        divider_frame.pack(fill='x', pady=15)

        divider_line = tk.Frame(divider_frame, bg='#1e232a', height=1)
        divider_line.pack(fill='x')

        or_label = tk.Label(inner_frame,
                            text="Don't have an account?",
                            bg='#041914',
                            fg='white',
                            font=('Arial', 11))
        or_label.pack(pady=(10, 5))

        # Sign up link
        signup_label = tk.Label(inner_frame,
                                text="Sign Up Here",
                                bg='#041914',
                                fg='#3ac89c',
                                font=('Arial', 12, 'bold', 'underline'),
                                cursor='hand2')
        signup_label.pack()
        signup_label.bind('<Button-1>', self.signup)

        # Bind events
        self.root.bind('<Return>', lambda event: self.login())

        # Focus on username entry
        self.username_entry.focus()

    def login(self):
        """Handle user login"""
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password!")
            return

        # Authenticate user
        user_data = self.db_manager.authenticate_user(username, password)

        if user_data:
            first_name, last_name, job = user_data
            messagebox.showinfo("Success", f"Welcome {first_name} {last_name}!\nJob Role: {job}")
            # Here you would open the main application
            self.open_main_application(first_name, last_name, job)
        else:
            messagebox.showerror("Error", "Invalid username or password!")
            self.password_var.set("")  # Clear password field

    def signup(self, event=None):
        """Open signup window"""
        SignupWindow(self.root, self.db_manager)

    def forgot_password(self, event=None):
        """Handle forgot password"""
        messagebox.showinfo("Forgot Password", "Password recovery functionality would be implemented here!")

    def open_main_application(self, first_name, last_name, job):
        """Open main application window based on job role"""
        try:
            if job.lower() == 'admin':
                # Hide login window
                self.root.withdraw()
                # Import and run dashboard
                import dashboard
                # You may need to modify dashboard.py to accept this call
                dashboard.window.mainloop() if hasattr(dashboard, 'window') else None
            elif job.lower() == 'employee':
                # Hide login window
                self.root.withdraw()
                # Import and run sales/billing module
                from billing import StockAppInventory
                # Create a temporary window for employee interface
                temp_root = tk.Tk()
                StockAppInventory(temp_root)
                temp_root.mainloop()
            else:
                messagebox.showerror("Error", "Invalid job role!")
        except ImportError as e:
            missing_file = "dashboard.py" if job.lower() == 'admin' else "sales.py"
            messagebox.showerror("Error",
                                 f"Could not find {missing_file}!\nPlease ensure the file exists in the same directory.")
        except Exception as e:
            messagebox.showerror("Error", f"Error opening application: {str(e)}")

    def on_closing(self):
        """Handle application closing"""
        self.db_manager.close_connection()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()