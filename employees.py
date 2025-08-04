from datetime import date
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from tkcalendar import DateEntry
import pymysql


def connect_database():
    try:
        connection = pymysql.connect(host='localhost', user='root', password='Gvsvg@2004')
        cursor = connection.cursor()
        cursor.execute("USE inventory_system")
        return cursor, connection
    except:
        messagebox.showerror('Error', 'Unable to connect to the database')
        return None, None

    return cursor, connection


def create_database_table():
    cursor, connection = connect_database()
    cursor.execute('CREATE DATABASE IF NOT EXISTS inventory_system')
    cursor.execute('USE inventory_system')
    cursor.execute('''CREATE TABLE IF NOT EXISTS employee_data
    (
        empid
        INT
        PRIMARY
        KEY,
        name
        VARCHAR
                      (
        100
                      ),
        email VARCHAR
                      (
                          100
                      ),gender VARCHAR
                      (
                          50
                      ),dob VARCHAR
                      (
                          30
                      ),contact VARCHAR
                      (
                          15
                      ),employement_type VARCHAR
                      (
                          50
                      ),education VARCHAR
                      (
                          50
                      ),
        work_shift VARCHAR
                      (
                          50
                      ),address VARCHAR
                      (
                          100
                      ), doj VARCHAR
                      (
                          30
                      ),salary INT, usertype VARCHAR
                      (
                          50
                      ),
        password VARCHAR
                      (
                          50
                      ))''')


def treeview_data():
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute('select * from employee_data')
        employee_record = cursor.fetchall()
        employee_treeview.delete(*employee_treeview.get_children())
        for record in employee_record:
            employee_treeview.insert('', END, values=record)
    except Exception as e:
        messagebox.showerror('Error', f'Error: {e}')
    finally:
        cursor.close()
        connection.close()


def select_data(event, empid_entry, name_entry, email_entry,
                dob_date_entry, gender_combobox, contact_entry,
                employe_type_combobox, education_combobox,
                work_shift_combobox,
                address_text, doj_date_entry, salary_entry,
                usertype_combobox, password_entry):
    index = employee_treeview.selection()
    content = employee_treeview.item(index)
    row = content['values']
    print(row)
    clear_fields(empid_entry, name_entry, email_entry,
                 dob_date_entry, gender_combobox, contact_entry,
                 employe_type_combobox, education_combobox,
                 work_shift_combobox,
                 address_text, doj_date_entry, salary_entry,
                 usertype_combobox, password_entry, False)
    empid_entry.insert(0, row[0])
    name_entry.insert(0, row[1])
    email_entry.insert(0, row[2])
    gender_combobox.set(row[3])
    dob_date_entry.set_date(row[4])
    contact_entry.insert(0, row[5])
    employe_type_combobox.set(row[6])
    education_combobox.set(row[7])
    work_shift_combobox.set(row[8])
    address_text.insert(1.0, row[9])
    doj_date_entry.set_date(row[10])
    salary_entry.insert(0, row[11])
    usertype_combobox.set(row[12])
    password_entry.insert(0, row[13])


def add_employee(empid, name, email, gender, dob, contact, employement_type, education, work_shift, address, doj,
                 salary, usertype, password):
    if (
            empid == '' or name == '' or email == '' or gender == 'Select Gender' or contact == '' or employement_type == 'Select type' or
            education == 'Select Education' or work_shift == 'Select Shift' or address == '\n' or salary == '' or
            usertype == 'Select User Type' or password == ''):

        messagebox.showerror('Error', 'All fields are required')
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute('USE inventory_system')
        try:
            cursor.execute('select empid from employee_data where empid=%s', (empid,))
            if cursor.fetchone():
                messagebox.showerror('Error', 'Employee ID already exists')
                return
            address=address.strip()
            cursor.execute('INSERT INTO employee_data VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                           (empid, name, email, gender, dob, contact, employement_type, education, work_shift, address,
                            doj, salary, usertype, password))

            connection.commit()
            treeview_data()
            messagebox.showinfo('Success', 'Employee details added successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Error: {e}')
        finally:
            cursor.close()
            connection.close()


def clear_fields(empid_entry, name_entry, email_entry,
                 dob_date_entry, gender_combobox, contact_entry,
                 employe_type_combobox, education_combobox, work_shift_combobox,
                 address_text, doj_date_entry, salary_entry, usertype_combobox, password_entry, check):
    empid_entry.delete(0, END)
    name_entry.delete(0, END)
    email_entry.delete(0, END)
    from datetime import datetime
    dob_date_entry.set_date(date.today())
    gender_combobox.set('Select Gender')
    contact_entry.delete(0, END)
    employe_type_combobox.set('Select Type')
    education_combobox.set('Select Education')
    work_shift_combobox.set('Select Shift')
    address_text.delete(1.0, END)
    doj_date_entry.set_date(date.today())
    salary_entry.delete(0, END)
    usertype_combobox.set('Select User Type')
    password_entry.delete(0, END)
    if check:
        employee_treeview.selection_remove(employee_treeview.selection())


def update_employee(empid, name, email, gender, dob, contact, employement_type,
                    education, work_shift, address, doj, salary, usertype, password):
    selected = employee_treeview.selection()
    if not selected:
        messagebox.showerror('Error', 'Employee not selected')

    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        try:
            cursor.execute('USE inventory_system')
            cursor.execute('select * from employee_data where empid=%s', (empid,))
            current_data = cursor.fetchone()
            current_data = current_data[1:]
            address=address.strip()

            new_data=(name, email, gender, dob, contact, employement_type,
                        education, work_shift, address, doj, salary, usertype, password)

            if current_data == new_data:
                messagebox.showinfo('Information', 'No changes detected')
                return
            cursor.execute('UPDATE employee_data SET name=%s, email=%s, gender=%s, dob=%s, contact=%s, employement_type=%s,'
                           ' education=%s, work_shift=%s, address=%s, doj=%s, salary=%s, usertype=%s, password=%s WHERE empid=%s',
                           (name, email, gender, dob, contact, employement_type,
                        education, work_shift, address, doj, salary, usertype, password,empid))
            connection.commit()
            treeview_data()
            messagebox.showinfo('Success', 'Employee details updated successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Error: {e}')
        finally:
            cursor.close()
            connection.close()

def delete_employee(empid,):
    selected = employee_treeview.selection()
    if not selected:
        messagebox.showerror('Error', 'Employee not selected')
    else:
        result=messagebox.askyesno('Confirm', 'Do you really want to delete this employee?')
        if result:
            cursor, connection = connect_database()
            if not cursor or not connection:
                return
            try:
                cursor.execute('USE inventory_system')
                cursor.execute('DELETE FROM employee_data WHERE empid=%s', (empid,))
                connection.commit()
                treeview_data()
                messagebox.showinfo('Success', 'Employee deleted successfully')
            except Exception as e:
                messagebox.showerror('Error', f'Error: {e}')
            finally:
                cursor.close()
                connection.close()

def search_employee(search_option, value):
    if search_option == 'Search By':
        messagebox.showerror('Error', 'Please select a valid search option.')
        return

    if value.strip() == '':
        messagebox.showerror('Error', 'Please enter a value to search.')
        return

    # Map search options to actual column names in the database
    search_column_map = {
        'Employee ID': 'empid',
        'Name': 'name',
        'Email': 'email',
        'Contact': 'contact',
        'Employement Type':'employement_type',
        'Education': 'education',
        'Work Shift': 'work_shift'
    }

    column_name = search_column_map.get(search_option)
    if not column_name:
        messagebox.showerror('Error', 'Invalid search field selected.')
        return

    cursor, connection = connect_database()
    if not cursor or not connection:
        return

    try:
        cursor.execute('USE inventory_system')

        # If the column is empid (integer), convert value and use '=' instead of LIKE
        if column_name == 'empid':
            query = f"SELECT * FROM employee_data WHERE {column_name} = %s"
            cursor.execute(query, (value,))
        else:
            query = f"SELECT * FROM employee_data WHERE {column_name} LIKE %s"
            cursor.execute(query, (f"%{value}%",))

        records = cursor.fetchall()

        # Clear the treeview before inserting new search results
        employee_treeview.delete(*employee_treeview.get_children())

        if records:
            for record in records:
                employee_treeview.insert('', END, values=record)
        else:
            messagebox.showinfo('No Results', 'No matching records found.')

    except Exception as e:
        messagebox.showerror('Database Error', str(e))
    finally:
        cursor.close()
        connection.close()

def show_all(search_entry,search_combobox):
    treeview_data()
    search_entry.delete(0, END)
    search_combobox.set('Search By')



def employee_form(window):
    global back_image, employee_treeview
    # Removed unmatched closing parenthesis from address_text grid line
    emp_frame1 = Frame(window, height=67, width=1300, bg='#073426')
    emp_frame1.place(x=0, y=100)
    emp_frame1Label = Label(emp_frame1, text="Manage Employee Details", font=("arial", 30, "bold"), bg='#073426',
                            fg='#3ac89c')
    emp_frame1Label.place(x=395, y=10)

    emp_frame2 = Frame(window, height=500, width=550, bg='#073426')
    emp_frame2.place(x=0, y=170)

    emp_frame3 = Frame(window, height=500, width=550, bg='#073426')
    emp_frame3.place(x=750, y=170)

    search_frame = Frame(emp_frame2, height=70, width=550, bg='white')
    search_frame.place(x=0, y=0)
    search_combobox = ttk.Combobox(search_frame, values=('Employee ID', 'Name', 'Email','Employement','Education','Work Shift'), font=('arial', 12), state='readonly')
    search_combobox.set('Search By')
    search_combobox.grid(row=0, column=1)
    search_entry = Entry(search_frame, font=('arial', 12))
    search_entry.grid(row=0, column=2, padx=10)
    search_button = Button(search_frame, text='Search', font=('arial', 10), cursor='hand2',command=lambda:search_employee(search_combobox.get(),search_entry.get()))
    search_button.grid(row=0, column=3, padx=10)
    showall_button = Button(search_frame, text='Show All', font=('arial', 10), cursor='hand2',command=lambda:show_all(salary_entry,search_combobox))
    showall_button.grid(row=0, column=4, padx=10)

    # Create a frame inside emp_frame2 to contain Treeview and scrollbars
    tree_frame = Frame(emp_frame2)
    tree_frame.place(x=0, y=30, width=550, height=470)

    # Scrollbars
    vertical_scrollbar = Scrollbar(tree_frame, orient=VERTICAL)
    horizontal_scrollbar = Scrollbar(tree_frame, orient=HORIZONTAL)

    # Treeview
    employee_treeview = ttk.Treeview(tree_frame,
                                     columns=['EmpId', 'Name', 'Email', 'gender', 'dob', 'contact', 'emp_type', 'ed',
                                              'work_shift', 'address', 'doj', 'salary', 'usertype', 'password'],
                                     show='headings',
                                     yscrollcommand=vertical_scrollbar.set,
                                     xscrollcommand=horizontal_scrollbar.set
                                     )

    # Configure scrollbars
    vertical_scrollbar.config(command=employee_treeview.yview)
    horizontal_scrollbar.config(command=employee_treeview.xview)

    # Place widgets using pack
    employee_treeview.pack(side=TOP, fill=BOTH, expand=True)
    vertical_scrollbar.pack(side=LEFT, fill=Y)
    horizontal_scrollbar.pack(side=BOTTOM, fill=X)

    employee_treeview.heading('EmpId', text='Employee ID')
    employee_treeview.heading('Name', text='Name')
    employee_treeview.heading('Email', text='Email')
    employee_treeview.heading('gender', text='Gender')
    employee_treeview.heading('dob', text='Date of Birth')
    employee_treeview.heading('contact', text='Contact')
    employee_treeview.heading('emp_type', text='Employee Type')
    employee_treeview.heading('ed', text='Education')
    employee_treeview.heading('work_shift', text='Work Shift')
    employee_treeview.heading('address', text='Address')
    employee_treeview.heading('doj', text='Date of Join')
    employee_treeview.heading('salary', text='Salary')
    employee_treeview.heading('usertype', text='User Type')

    employee_treeview.column('EmpId', width=60)
    employee_treeview.column('Name', width=140)
    employee_treeview.column('Email', width=180)
    employee_treeview.column('gender', width=80)
    employee_treeview.column('dob', width=100)
    employee_treeview.column('contact', width=100)
    employee_treeview.column('emp_type', width=120)
    employee_treeview.column('ed', width=120)
    employee_treeview.column('work_shift', width=100)
    employee_treeview.column('address', width=200)
    employee_treeview.column('doj', width=100)
    employee_treeview.column('salary', width=140)
    employee_treeview.column('usertype', width=120)

    treeview_data()

    # Scrollable canvas setup
    container = LabelFrame(emp_frame3, text='Employee Details', font=('times new roman', 15, 'bold'),
                           bg='white', fg='#073426', bd=2, relief=RIDGE)
    container.place(x=10, y=10, width=530, height=420)

    canvas = Canvas(container, bg='white', highlightthickness=0, height=370)  # You can tweak height
    canvas.pack(side=LEFT, fill=BOTH)

    scrollbar = Scrollbar(container, orient=VERTICAL, command=canvas.yview)
    scrollbar.pack(side=RIGHT, fill=Y)

    canvas.configure(yscrollcommand=scrollbar.set)

    def on_frame_configure(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    form_frame = Frame(canvas, bg='white')
    canvas.create_window((0, 0), window=form_frame, anchor='nw')

    form_frame.bind("<Configure>", on_frame_configure)

    style_opts = {'font': ('times new roman', 12), 'bg': 'white'}
    entry_opts = {'font': ('times new roman', 12), 'relief': GROOVE, 'bd': 2, 'width': 23}

    # Place widgets in form_frame (scrollable content)
    Label(form_frame, text='Emp ID', **style_opts).grid(row=0, column=0, padx=10, pady=5, sticky='w')
    empid_entry = Entry(form_frame, **entry_opts)
    empid_entry.grid(row=0, column=1, padx=10, pady=5)

    Label(form_frame, text='Name', **style_opts).grid(row=1, column=0, padx=10, pady=5, sticky='w')
    name_entry = Entry(form_frame, **entry_opts)
    name_entry.grid(row=1, column=1, padx=10, pady=5)

    Label(form_frame, text='Email', **style_opts).grid(row=2, column=0, padx=10, pady=5, sticky='w')
    email_entry = Entry(form_frame, **entry_opts)
    email_entry.grid(row=2, column=1, padx=10, pady=5)

    Label(form_frame, text='Gender', **style_opts).grid(row=3, column=0, padx=10, pady=5, sticky='w')
    gender_combobox = ttk.Combobox(form_frame, values=('Male', 'Female', 'Others'),
                                   font=('times new roman', 12), state='readonly', width=21)
    gender_combobox.grid(row=3, column=1, padx=10, pady=5)

    Label(form_frame, text='DOB', **style_opts).grid(row=4, column=0, padx=10, pady=5, sticky='w')
    dob_date_entry = DateEntry(form_frame, font=('times new roman', 12), state='readonly',
                               date_pattern='dd/MM/yyyy', width=21)
    dob_date_entry.grid(row=4, column=1, padx=10, pady=5)

    Label(form_frame, text='Contact', **style_opts).grid(row=5, column=0, padx=10, pady=5, sticky='w')
    contact_entry = Entry(form_frame, **entry_opts)
    contact_entry.grid(row=5, column=1, padx=10, pady=5)

    Label(form_frame, text='Employment Type', **style_opts).grid(row=6, column=0, padx=10, pady=5, sticky='w')
    employe_type_combobox = ttk.Combobox(form_frame, values=('Full Time', 'Part Time', 'Casual', 'Contract', 'Intern'),
                                         font=('times new roman', 12), state='readonly', width=21)
    employe_type_combobox.grid(row=6, column=1, padx=10, pady=5)

    Label(form_frame, text='Education', **style_opts).grid(row=7, column=0, padx=10, pady=5, sticky='w')
    education_combobox = ttk.Combobox(form_frame,
                                      values=('B.Tech', 'B.Com', 'M.Tech', 'M.Com', 'B.Sc', 'M.Sc', 'BBA', 'MBA', 'LLB',
                                              'LLM', 'B.Arch', 'M.Arch'),
                                      font=('times new roman', 12), state='readonly', width=21)
    education_combobox.grid(row=7, column=1, padx=10, pady=5)

    Label(form_frame, text='Work Shift', **style_opts).grid(row=8, column=0, padx=10, pady=5, sticky='w')
    work_shift_combobox = ttk.Combobox(form_frame, values=('Morning', 'Evening', 'Night'),
                                       font=('times new roman', 12), state='readonly', width=21)
    work_shift_combobox.grid(row=8, column=1, padx=10, pady=5)

    Label(form_frame, text='Address', font=('times new roman', 12), bg='white').grid(row=9, column=0, padx=10, pady=5,
                                                                                     sticky='nw')
    address_text = Text(form_frame, height=3, width=21, font=('times new roman', 12), relief=GROOVE, bd=2)
    address_text.grid(row=9, column=1, padx=10, pady=5)  # FIXED LINE - removed unmatched ")"

    Label(form_frame, text='DOJ', **style_opts).grid(row=10, column=0, padx=10, pady=5, sticky='w')
    doj_date_entry = DateEntry(form_frame, font=('times new roman', 12), state='readonly',
                               date_pattern='dd/MM/yyyy', width=21)
    doj_date_entry.grid(row=10, column=1, padx=10, pady=5)

    Label(form_frame, text='Salary', **style_opts).grid(row=11, column=0, padx=10, pady=5, sticky='w')
    salary_entry = Entry(form_frame, **entry_opts)
    salary_entry.grid(row=11, column=1, padx=10, pady=5)

    Label(form_frame, text='User Type', **style_opts).grid(row=12, column=0, padx=10, pady=5, sticky='w')
    usertype_combobox = ttk.Combobox(form_frame, values=('Admin', 'Employee'), font=('times new roman', 12),
                                     state='readonly', width=21)
    usertype_combobox.grid(row=12, column=1, padx=10, pady=5)

    Label(form_frame, text='Password', **style_opts).grid(row=13, column=0, padx=10, pady=5, sticky='w')
    password_entry = Entry(form_frame, **entry_opts, show='*')
    password_entry.grid(row=13, column=1, padx=10, pady=5)

    # Buttons Frame (outside scroll area)
    button_frame = Frame(emp_frame3, bg='#073426')
    button_frame.place(x=10, y=440, width=530)

    add_btn = Button(button_frame, text='Add', font=('arial', 12, 'bold'), bg='#28a745', fg='white',
                     width=10, cursor='hand2', relief=RAISED, bd=2,
                     command=lambda: add_employee(empid_entry.get(), name_entry.get(), email_entry.get(),
                                                  gender_combobox.get(),
                                                  dob_date_entry.get(), contact_entry.get(),
                                                  employe_type_combobox.get(),
                                                  education_combobox.get(), work_shift_combobox.get(),
                                                  address_text.get(1.0, END),
                                                  doj_date_entry.get(), salary_entry.get(), usertype_combobox.get(),
                                                  password_entry.get()))
    add_btn.grid(row=0, column=0, padx=10, pady=10)

    update_btn = Button(button_frame, text='Update', font=('arial', 12, 'bold'), bg='#ffc107', fg='white', width=10,
                        cursor='hand2', relief=RAISED, bd=2,
                        command=lambda: update_employee(empid_entry.get(), name_entry.get(), email_entry.get(),
                                                        gender_combobox.get(),
                                                        dob_date_entry.get(), contact_entry.get(),
                                                        employe_type_combobox.get(),
                                                        education_combobox.get(), work_shift_combobox.get(),
                                                        address_text.get(1.0, END),
                                                        doj_date_entry.get(), salary_entry.get(),
                                                        usertype_combobox.get(),
                                                        password_entry.get()))
    update_btn.grid(row=0, column=1, padx=10, pady=10)

    delete_btn = Button(button_frame, text='Delete', font=('arial', 12, 'bold'), bg='#dc3545', fg='white',
                        width=10, cursor='hand2', relief=RAISED, bd=2, command=lambda:delete_employee(empid_entry.get()))
    delete_btn.grid(row=0, column=2, padx=10, pady=10)

    clear_btn = Button(button_frame, text='Clear', font=('arial', 12, 'bold'), bg='#17a2b8', fg='white', width=10,
                       cursor='hand2', relief=RAISED, bd=2,
                       command=lambda: clear_fields(empid_entry, name_entry, email_entry,
                                                    dob_date_entry, gender_combobox, contact_entry,
                                                    employe_type_combobox, education_combobox, work_shift_combobox,
                                                    address_text, doj_date_entry, salary_entry, usertype_combobox,
                                                    password_entry, True))
    clear_btn.grid(row=0, column=3, padx=10, pady=10)
    employee_treeview.bind('<ButtonRelease-1>', lambda event: select_data(event, empid_entry, name_entry, email_entry,
                                                                          dob_date_entry, gender_combobox,
                                                                          contact_entry,
                                                                          employe_type_combobox, education_combobox,
                                                                          work_shift_combobox,
                                                                          address_text, doj_date_entry, salary_entry,
                                                                          usertype_combobox, password_entry))

    # Enable mousewheel scrolling (Windows)
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvas.bind_all("<MouseWheel>", _on_mousewheel)
    canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))  # For Linux
    canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))  # For Linux

    def forget_frames1():
        emp_frame1.place_forget()
        emp_frame2.place_forget()
        emp_frame3.place_forget()

    back_button = Button(emp_frame1, text='<-Back', font=('arial', 20), bg='white', fg='black', bd=0, cursor='hand2',
                         command=lambda: forget_frames1())
    back_button.place(x=0, y=20)

    create_database_table()

