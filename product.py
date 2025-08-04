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


def create_product_database_table():
    cursor, connection = connect_database()
    cursor.execute('CREATE DATABASE IF NOT EXISTS inventory_system')
    cursor.execute('USE inventory_system')
    cursor.execute('''CREATE TABLE IF NOT EXISTS product_data
    (
        id
        INT
        PRIMARY
        KEY
        AUTO_INCREMENT,
        category
        VARCHAR
                      (
        100
                      ),
        supplier VARCHAR
                      (
                          100
                      ),
        name VARCHAR
                      (
                          100
                      ),
        price DECIMAL
                      (
                          10,
                          2
                      ),
        quantity INT,
        status VARCHAR
                      (
                          50
                      )
        )''')


def product_treeview_data():
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute('select * from product_data')
        product_record = cursor.fetchall()
        product_treeview.delete(*product_treeview.get_children())
        for record in product_record:
            product_treeview.insert('', END, values=record)
    except Exception as e:
        messagebox.showerror('Error', f'Error: {e}')
    finally:
        cursor.close()
        connection.close()


def select_product_data(event, category_combobox, supplier_combobox, name_entry,
                        price_entry, quantity_entry, status_combobox):
    index = product_treeview.selection()
    content = product_treeview.item(index)
    row = content['values']
    print(row)
    clear_product_fields(category_combobox, supplier_combobox, name_entry,
                         price_entry, quantity_entry, status_combobox, False)
    if row:
        category_combobox.set(row[1])
        supplier_combobox.set(row[2])
        name_entry.insert(0, row[3])
        price_entry.insert(0, row[4])
        quantity_entry.insert(0, row[5])
        status_combobox.set(row[6])


def add_product(category, supplier, name, price, quantity, status):
    if (category == 'Select' or supplier == 'Select' or name == '' or
            price == '' or quantity == '' or status == 'Select'):
        messagebox.showerror('Error', 'All fields are required')
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute('USE inventory_system')
        try:
            cursor.execute(
                'INSERT INTO product_data (category, supplier, name, price, quantity, status) VALUES (%s,%s,%s,%s,%s,%s)',
                (category, supplier, name, price, quantity, status))
            connection.commit()
            product_treeview_data()
            messagebox.showinfo('Success', 'Product details added successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Error: {e}')
        finally:
            cursor.close()
            connection.close()


def clear_product_fields(category_combobox, supplier_combobox, name_entry,
                         price_entry, quantity_entry, status_combobox, check):
    category_combobox.set('Select')
    supplier_combobox.set('Select')
    name_entry.delete(0, END)
    price_entry.delete(0, END)
    quantity_entry.delete(0, END)
    status_combobox.set('Select')
    if check:
        product_treeview.selection_remove(product_treeview.selection())


def update_product(category, supplier, name, price, quantity, status):
    selected = product_treeview.selection()
    if not selected:
        messagebox.showerror('Error', 'Product not selected')
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        try:
            cursor.execute('USE inventory_system')
            # Get the ID of the selected product
            index = product_treeview.selection()[0]
            product_id = product_treeview.item(index)['values'][0]

            cursor.execute('select * from product_data where id=%s', (product_id,))
            current_data = cursor.fetchone()
            current_data = current_data[1:]  # Remove ID

            new_data = (category, supplier, name, price, quantity, status)

            if current_data == new_data:
                messagebox.showinfo('Information', 'No changes detected')
                return

            cursor.execute(
                'UPDATE product_data SET category=%s, supplier=%s, name=%s, price=%s, quantity=%s, status=%s WHERE id=%s',
                (category, supplier, name, price, quantity, status, product_id))
            connection.commit()
            product_treeview_data()
            messagebox.showinfo('Success', 'Product details updated successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Error: {e}')
        finally:
            cursor.close()
            connection.close()


def delete_product():
    selected = product_treeview.selection()
    if not selected:
        messagebox.showerror('Error', 'Product not selected')
    else:
        result = messagebox.askyesno('Confirm', 'Do you really want to delete this product?')
        if result:
            cursor, connection = connect_database()
            if not cursor or not connection:
                return
            try:
                cursor.execute('USE inventory_system')
                # Get the ID of the selected product
                index = product_treeview.selection()[0]
                product_id = product_treeview.item(index)['values'][0]

                cursor.execute('DELETE FROM product_data WHERE id=%s', (product_id,))
                connection.commit()
                product_treeview_data()
                messagebox.showinfo('Success', 'Product deleted successfully')
            except Exception as e:
                messagebox.showerror('Error', f'Error: {e}')
            finally:
                cursor.close()
                connection.close()


def search_product(search_option, value):
    if search_option == 'Search By':
        messagebox.showerror('Error', 'Please select a valid search option.')
        return

    if value.strip() == '':
        messagebox.showerror('Error', 'Please enter a value to search.')
        return

    # Map search options to actual column names in the database
    search_column_map = {
        'Category': 'category',
        'Supplier': 'supplier',
        'Name': 'name',
        'Price': 'price',
        'Status': 'status'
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

        # If the column is price (decimal), convert value and use '=' instead of LIKE
        if column_name == 'price':
            query = f"SELECT * FROM product_data WHERE {column_name} = %s"
            cursor.execute(query, (value,))
        else:
            query = f"SELECT * FROM product_data WHERE {column_name} LIKE %s"
            cursor.execute(query, (f"%{value}%",))

        records = cursor.fetchall()

        # Clear the treeview before inserting new search results
        product_treeview.delete(*product_treeview.get_children())

        if records:
            for record in records:
                product_treeview.insert('', END, values=record)
        else:
            messagebox.showinfo('No Results', 'No matching records found.')

    except Exception as e:
        messagebox.showerror('Database Error', str(e))
    finally:
        cursor.close()
        connection.close()


def show_all_products(search_entry, search_combobox):
    product_treeview_data()
    search_entry.delete(0, END)
    search_combobox.set('Search By')


def product_form(window):
    global product_treeview

    # Main header frame
    product_frame1 = Frame(window, height=67, width=1300, bg='#073426')
    product_frame1.place(x=0, y=100)
    product_frame1Label = Label(product_frame1, text="Manage Product Details", font=("arial", 30, "bold"), bg='#073426',
                                fg='#3ac89c')
    product_frame1Label.place(x=395, y=10)

    # Left frame for product list and search
    product_frame2 = Frame(window, height=500, width=550, bg='#073426')
    product_frame2.place(x=0, y=170)

    # Right frame for product details form
    product_frame3 = Frame(window, height=500, width=550, bg='#073426')
    product_frame3.place(x=750, y=170)

    # Search frame
    search_frame = Frame(product_frame2, height=70, width=550, bg='white')
    search_frame.place(x=0, y=0)
    search_combobox = ttk.Combobox(search_frame, values=('Category', 'Supplier', 'Name','Price','Status'),
                                   font=('arial', 12), state='readonly')
    search_combobox.set('Search By')
    search_combobox.grid(row=0, column=1)
    search_entry = Entry(search_frame, font=('arial', 12))
    search_entry.grid(row=0, column=2, padx=10)
    search_button = Button(search_frame, text='Search', font=('arial', 10), cursor='hand2',
                           command=lambda: search_product(search_combobox.get(), search_entry.get()))
    search_button.grid(row=0, column=3, padx=10)
    showall_button = Button(search_frame, text='Show All', font=('arial', 10), cursor='hand2',
                            command=lambda: show_all_products(search_entry, search_combobox))
    showall_button.grid(row=0, column=4, padx=10)
    # Create a frame inside product_frame2 to contain Treeview and scrollbars
    tree_frame = Frame(product_frame2)
    tree_frame.place(x=0, y=30, width=550, height=470)

    # Scrollbars
    vertical_scrollbar = Scrollbar(tree_frame, orient=VERTICAL)
    horizontal_scrollbar = Scrollbar(tree_frame, orient=HORIZONTAL)

    # Treeview
    product_treeview = ttk.Treeview(tree_frame,
                                    columns=['ID', 'Category', 'Supplier', 'Name', 'Price', 'Quantity', 'Status'],
                                    show='headings',
                                    yscrollcommand=vertical_scrollbar.set,
                                    xscrollcommand=horizontal_scrollbar.set)

    # Configure scrollbars
    vertical_scrollbar.config(command=product_treeview.yview)
    horizontal_scrollbar.config(command=product_treeview.xview)

    # Place widgets using pack
    product_treeview.pack(side=TOP, fill=BOTH, expand=True)
    vertical_scrollbar.pack(side=LEFT, fill=Y)
    horizontal_scrollbar.pack(side=BOTTOM, fill=X)

    # Configure headings
    product_treeview.heading('ID', text='ID')
    product_treeview.heading('Category', text='Category')
    product_treeview.heading('Supplier', text='Supplier')
    product_treeview.heading('Name', text='Name')
    product_treeview.heading('Price', text='Price')
    product_treeview.heading('Quantity', text='Quantity')
    product_treeview.heading('Status', text='Status')

    # Configure column widths
    product_treeview.column('ID', width=50)
    product_treeview.column('Category', width=120)
    product_treeview.column('Supplier', width=100)
    product_treeview.column('Name', width=150)
    product_treeview.column('Price', width=80)
    product_treeview.column('Quantity', width=80)
    product_treeview.column('Status', width=80)

    product_treeview_data()

    # Product Details Form Frame
    container = LabelFrame(product_frame3, text='Product Details', font=('times new roman', 15, 'bold'),
                           bg='white', fg='#073426', bd=2, relief=RIDGE)
    container.place(x=10, y=10, width=530, height=420)

    style_opts = {'font': ('times new roman', 12), 'bg': 'white'}
    entry_opts = {'font': ('times new roman', 12), 'relief': GROOVE, 'bd': 2, 'width': 23}

    # Category
    Label(container, text='Category', **style_opts).place(x=20, y=30)
    category_combobox = ttk.Combobox(container, values=('Electronics', 'Office Supplies', 'Industrial Machinery',
                                                        'Medical Equipment', 'Automotive Parts',
                                                        'Construction Materials',
                                                        'IT Services', 'Furniture and Fixtures', 'Food and Beverages',
                                                        'Cleaning Supplies', 'Clothing and Apparel', 'Sporting Goods',
                                                        'Musical Instruments', 'Gardening Tools', 'Pet Supplies'),
                                     font=('times new roman', 12), state='readonly', width=21)
    category_combobox.set('Select')
    category_combobox.place(x=280, y=30)

    # Supplier
    Label(container, text='Supplier', **style_opts).place(x=20, y=80)
    supplier_combobox = ttk.Combobox(container, values=('Ramesh Kumar', 'Suresh Gupta', 'Amit Singh', 'Rajesh Verma',
                                                        'Sunil Sharma', 'Anil Agarwal', 'Vikram Joshi', 'Mukesh Jain',
                                                        'Kiran Patel', 'Ravi Desai', 'Deepak Mehta', 'Manoj Tiwari',
                                                        'Nitin Malhotra', 'Arjun Chauhan', 'Tarun Kapoor'),
                                     font=('times new roman', 12), state='readonly', width=21)
    supplier_combobox.set('Select')
    supplier_combobox.place(x=280, y=80)

    # Name
    Label(container, text='Name', **style_opts).place(x=20, y=130)
    name_entry = Entry(container, **entry_opts)
    name_entry.place(x=280, y=130)

    # Price
    Label(container, text='Price', **style_opts).place(x=20, y=180)
    price_entry = Entry(container, **entry_opts)
    price_entry.place(x=280, y=180)

    # Quantity
    Label(container, text='Quantity', **style_opts).place(x=20, y=230)
    quantity_entry = Entry(container, **entry_opts)
    quantity_entry.place(x=280, y=230)

    # Status
    Label(container, text='Status', **style_opts).place(x=20, y=280)
    status_combobox = ttk.Combobox(container, values=('Active', 'Inactive', 'Out of Stock'),
                                   font=('times new roman', 12), state='readonly', width=21)
    status_combobox.set('Select')
    status_combobox.place(x=280, y=280)

    # Buttons Frame
    button_frame = Frame(product_frame3, bg='#073426')
    button_frame.place(x=10, y=440, width=530)

    save_btn = Button(button_frame, text='Save', font=('arial', 12, 'bold'), bg='#28a745', fg='white',
                      width=10, cursor='hand2', relief=RAISED, bd=2,
                      command=lambda: add_product(category_combobox.get(), supplier_combobox.get(), name_entry.get(),
                                                  price_entry.get(), quantity_entry.get(), status_combobox.get()))
    save_btn.grid(row=0, column=0, padx=10, pady=10)

    update_btn = Button(button_frame, text='Update', font=('arial', 12, 'bold'), bg='#ffc107', fg='white', width=10,
                        cursor='hand2', relief=RAISED, bd=2,
                        command=lambda: update_product(category_combobox.get(), supplier_combobox.get(),
                                                       name_entry.get(),
                                                       price_entry.get(), quantity_entry.get(), status_combobox.get()))
    update_btn.grid(row=0, column=1, padx=10, pady=10)

    delete_btn = Button(button_frame, text='Delete', font=('arial', 12, 'bold'), bg='#dc3545', fg='white',
                        width=10, cursor='hand2', relief=RAISED, bd=2, command=lambda: delete_product())
    delete_btn.grid(row=0, column=2, padx=10, pady=10)

    clear_btn = Button(button_frame, text='Clear', font=('arial', 12, 'bold'), bg='#17a2b8', fg='white', width=10,
                       cursor='hand2', relief=RAISED, bd=2,
                       command=lambda: clear_product_fields(category_combobox, supplier_combobox, name_entry,
                                                            price_entry, quantity_entry, status_combobox, True))
    clear_btn.grid(row=0, column=3, padx=10, pady=10)

    # Bind treeview selection event
    product_treeview.bind('<ButtonRelease-1>', lambda event: select_product_data(event, category_combobox,
                                                                                 supplier_combobox, name_entry,
                                                                                 price_entry, quantity_entry,
                                                                                 status_combobox))

    def forget_product_frames():
        product_frame1.place_forget()
        product_frame2.place_forget()
        product_frame3.place_forget()

    back_button = Button(product_frame1, text='<-Back', font=('arial', 20), bg='white', fg='black', bd=0,
                         cursor='hand2',
                         command=lambda: forget_product_frames())
    back_button.place(x=0, y=20)

    create_product_database_table()