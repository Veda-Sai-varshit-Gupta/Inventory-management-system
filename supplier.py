from datetime import date
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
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


def create_supplier_database_table():
    cursor, connection = connect_database()
    cursor.execute('CREATE DATABASE IF NOT EXISTS inventory_system')
    cursor.execute('USE inventory_system')
    cursor.execute('''CREATE TABLE IF NOT EXISTS supplier_data
    (
        invoice_no
        VARCHAR
                      (
        50
                      )
        PRIMARY
        KEY,
        supplier_name
        VARCHAR
                      (
                          100
                      ),
        contact VARCHAR
                      (
                          15
                      ),
        description VARCHAR
                      (
                          200
                      )
        )''')


def supplier_treeview_data():
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute('select * from supplier_data')
        supplier_record = cursor.fetchall()
        supplier_treeview.delete(*supplier_treeview.get_children())
        for record in supplier_record:
            supplier_treeview.insert('', END, values=record)
    except Exception as e:
        messagebox.showerror('Error', f'Error: {e}')
    finally:
        cursor.close()
        connection.close()


def supplier_select_data(event, invoice_no_entry, supplier_name_entry, contact_entry, description_text):
    index = supplier_treeview.selection()
    content = supplier_treeview.item(index)
    row = content['values']
    print(row)
    supplier_clear_fields(invoice_no_entry, supplier_name_entry, contact_entry, description_text, False)
    invoice_no_entry.insert(0, row[0])
    supplier_name_entry.insert(0, row[1])
    contact_entry.insert(0, row[2])
    description_text.insert(1.0, row[3])


def add_supplier(invoice_no, supplier_name, contact, description):
    if (invoice_no == '' or supplier_name == '' or contact == '' or description == '\n'):
        messagebox.showerror('Error', 'All fields are required')
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute('USE inventory_system')
        try:
            cursor.execute('select invoice_no from supplier_data where invoice_no=%s', (invoice_no,))
            if cursor.fetchone():
                messagebox.showerror('Error', 'Invoice Number already exists')
                return
            description = description.strip()
            cursor.execute('INSERT INTO supplier_data VALUES (%s,%s,%s,%s)',
                           (invoice_no, supplier_name, contact, description))

            connection.commit()
            supplier_treeview_data()
            messagebox.showinfo('Success', 'Supplier details added successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Error: {e}')
        finally:
            cursor.close()
            connection.close()


def supplier_clear_fields(invoice_no_entry, supplier_name_entry, contact_entry, description_text, check):
    invoice_no_entry.delete(0, END)
    supplier_name_entry.delete(0, END)
    contact_entry.delete(0, END)
    description_text.delete(1.0, END)
    if check:
        supplier_treeview.selection_remove(supplier_treeview.selection())


def update_supplier(invoice_no, supplier_name, contact, description):
    selected = supplier_treeview.selection()
    if not selected:
        messagebox.showerror('Error', 'Supplier not selected')
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        try:
            cursor.execute('USE inventory_system')
            cursor.execute('select * from supplier_data where invoice_no=%s', (invoice_no,))
            current_data = cursor.fetchone()
            current_data = current_data[1:]
            description = description.strip()

            new_data = (supplier_name, contact, description)

            if current_data == new_data:
                messagebox.showinfo('Information', 'No changes detected')
                return
            cursor.execute('UPDATE supplier_data SET supplier_name=%s, contact=%s, description=%s WHERE invoice_no=%s',
                           (supplier_name, contact, description, invoice_no))
            connection.commit()
            supplier_treeview_data()
            messagebox.showinfo('Success', 'Supplier details updated successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Error: {e}')
        finally:
            cursor.close()
            connection.close()


def delete_supplier(invoice_no):
    selected = supplier_treeview.selection()
    if not selected:
        messagebox.showerror('Error', 'Supplier not selected')
    else:
        result = messagebox.askyesno('Confirm', 'Do you really want to delete this supplier?')
        if result:
            cursor, connection = connect_database()
            if not cursor or not connection:
                return
            try:
                cursor.execute('USE inventory_system')
                cursor.execute('DELETE FROM supplier_data WHERE invoice_no=%s', (invoice_no,))
                connection.commit()
                supplier_treeview_data()
                messagebox.showinfo('Success', 'Supplier deleted successfully')
            except Exception as e:
                messagebox.showerror('Error', f'Error: {e}')
            finally:
                cursor.close()
                connection.close()


def search_supplier(search_option, value):
    if search_option == 'Search By':
        messagebox.showerror('Error', 'Please select a valid search option.')
        return

    if value.strip() == '':
        messagebox.showerror('Error', 'Please enter a value to search.')
        return

    # Map search options to actual column names in the database
    search_column_map = {
        'Invoice No': 'invoice_no',
        'Name': 'supplier_name',
        'Contact': 'contact'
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

        query = f"SELECT * FROM supplier_data WHERE {column_name} LIKE %s"
        cursor.execute(query, (f"%{value}%",))

        records = cursor.fetchall()

        # Clear the treeview before inserting new search results
        supplier_treeview.delete(*supplier_treeview.get_children())

        if records:
            for record in records:
                supplier_treeview.insert('', END, values=record)
        else:
            messagebox.showinfo('No Results', 'No matching records found.')

    except Exception as e:
        messagebox.showerror('Database Error', str(e))
    finally:
        cursor.close()
        connection.close()


def supplier_show_all(search_entry, search_combobox):
    supplier_treeview_data()
    search_entry.delete(0, END)
    search_combobox.set('Search By')


def supplier_form(window):
    global back_image, supplier_treeview

    # Header Frame
    supplier_frame1 = Frame(window, height=67, width=1300, bg='#073426')
    supplier_frame1.place(x=0, y=100)
    supplier_frame1Label = Label(supplier_frame1, text="Manage Supplier Details", font=("arial", 30, "bold"),
                                 bg='#073426',
                                 fg='#3ac89c')
    supplier_frame1Label.place(x=395, y=10)

    # Left Frame - Treeview
    supplier_frame2 = Frame(window, height=500, width=550, bg='#073426')
    supplier_frame2.place(x=0, y=170)

    # Right Frame - Form
    supplier_frame3 = Frame(window, height=500, width=550, bg='#073426')
    supplier_frame3.place(x=750, y=170)

    # Search Frame
    search_frame = Frame(supplier_frame2, height=70, width=550, bg='white')
    search_frame.place(x=0, y=0)
    search_combobox = ttk.Combobox(search_frame, values=('Invoice No', 'Name', 'Contact'),
                                   font=('arial', 12), state='readonly')
    search_combobox.set('Search By')
    search_combobox.grid(row=0, column=1)
    search_entry = Entry(search_frame, font=('arial', 12))
    search_entry.grid(row=0, column=2, padx=10)
    search_button = Button(search_frame, text='Search', font=('arial', 10), cursor='hand2',
                           command=lambda: search_supplier(search_combobox.get(), search_entry.get()))
    search_button.grid(row=0, column=3, padx=10)
    showall_button = Button(search_frame, text='Show All', font=('arial', 10), cursor='hand2',
                            command=lambda: supplier_show_all(search_entry, search_combobox))
    showall_button.grid(row=0, column=4, padx=10)

    # Create a frame inside supplier_frame2 to contain Treeview and scrollbars
    tree_frame = Frame(supplier_frame2)
    tree_frame.place(x=0, y=30, width=550, height=470)

    # Scrollbars
    vertical_scrollbar = Scrollbar(tree_frame, orient=VERTICAL)
    horizontal_scrollbar = Scrollbar(tree_frame, orient=HORIZONTAL)

    # Treeview
    supplier_treeview = ttk.Treeview(tree_frame,
                                     columns=['Invoice_No', 'Name', 'Contact', 'Description'],
                                     show='headings',
                                     yscrollcommand=vertical_scrollbar.set,
                                     xscrollcommand=horizontal_scrollbar.set
                                     )

    # Configure scrollbars
    vertical_scrollbar.config(command=supplier_treeview.yview)
    horizontal_scrollbar.config(command=supplier_treeview.xview)

    # Place widgets using pack
    supplier_treeview.pack(side=TOP, fill=BOTH, expand=True)
    vertical_scrollbar.pack(side=LEFT, fill=Y)
    horizontal_scrollbar.pack(side=BOTTOM, fill=X)

    supplier_treeview.heading('Invoice_No', text='Invoice No.')
    supplier_treeview.heading('Name', text='Name')
    supplier_treeview.heading('Contact', text='Contact')
    supplier_treeview.heading('Description', text='Description')

    supplier_treeview.column('Invoice_No', width=100)
    supplier_treeview.column('Name', width=140)
    supplier_treeview.column('Contact', width=100)
    supplier_treeview.column('Description', width=200)

    supplier_treeview_data()

    # Form Frame (Right side)
    container = LabelFrame(supplier_frame3, text='Supplier Details', font=('times new roman', 15, 'bold'),
                           bg='white', fg='#073426', bd=2, relief=RIDGE)
    container.place(x=10, y=10, width=530, height=380)

    style_opts = {'font': ('times new roman', 12), 'bg': 'white'}
    entry_opts = {'font': ('times new roman', 12), 'relief': GROOVE, 'bd': 2, 'width': 30}

    # Invoice No
    Label(container, text='Invoice No.', **style_opts).place(x=20, y=30)
    invoice_no_entry = Entry(container, **entry_opts)
    invoice_no_entry.place(x=150, y=30)

    # Supplier Name
    Label(container, text='Supplier Name', **style_opts).place(x=20, y=80)
    supplier_name_entry = Entry(container, **entry_opts)
    supplier_name_entry.place(x=150, y=80)

    # Contact
    Label(container, text='Contact', **style_opts).place(x=20, y=130)
    contact_entry = Entry(container, **entry_opts)
    contact_entry.place(x=150, y=130)

    # Description
    Label(container, text='Description', **style_opts).place(x=20, y=180)
    description_text = Text(container, height=6, width=37, font=('times new roman', 12), relief=GROOVE, bd=2)
    description_text.place(x=150, y=180)

    # Buttons Frame
    button_frame = Frame(supplier_frame3, bg='#073426')
    button_frame.place(x=10, y=400, width=530)

    add_btn = Button(button_frame, text='Save', font=('arial', 12, 'bold'), bg='#28a745', fg='white',
                     width=10, cursor='hand2', relief=RAISED, bd=2,
                     command=lambda: add_supplier(invoice_no_entry.get(), supplier_name_entry.get(),
                                                  contact_entry.get(), description_text.get(1.0, END)))
    add_btn.grid(row=0, column=0, padx=10, pady=10)

    update_btn = Button(button_frame, text='Update', font=('arial', 12, 'bold'), bg='#ffc107', fg='white', width=10,
                        cursor='hand2', relief=RAISED, bd=2,
                        command=lambda: update_supplier(invoice_no_entry.get(), supplier_name_entry.get(),
                                                        contact_entry.get(), description_text.get(1.0, END)))
    update_btn.grid(row=0, column=1, padx=10, pady=10)

    delete_btn = Button(button_frame, text='Delete', font=('arial', 12, 'bold'), bg='#dc3545', fg='white',
                        width=10, cursor='hand2', relief=RAISED, bd=2,
                        command=lambda: delete_supplier(invoice_no_entry.get()))
    delete_btn.grid(row=0, column=2, padx=10, pady=10)

    clear_btn = Button(button_frame, text='Clear', font=('arial', 12, 'bold'), bg='#17a2b8', fg='white', width=10,
                       cursor='hand2', relief=RAISED, bd=2,
                       command=lambda: supplier_clear_fields(invoice_no_entry, supplier_name_entry,
                                                             contact_entry, description_text, True))
    clear_btn.grid(row=0, column=3, padx=10, pady=10)

    # Bind treeview selection event
    supplier_treeview.bind('<ButtonRelease-1>', lambda event: supplier_select_data(event, invoice_no_entry,
                                                                                   supplier_name_entry,
                                                                                   contact_entry, description_text))

    # Back button
    def forget_supplier_frames():
        supplier_frame1.place_forget()
        supplier_frame2.place_forget()
        supplier_frame3.place_forget()

    back_button = Button(supplier_frame1, text='<-Back', font=('arial', 20), bg='white', fg='black', bd=0,
                         cursor='hand2',
                         command=lambda: forget_supplier_frames())
    back_button.place(x=0, y=20)

    create_supplier_database_table()