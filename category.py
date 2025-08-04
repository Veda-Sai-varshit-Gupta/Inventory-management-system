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


def create_category_table():
    cursor, connection = connect_database()
    cursor.execute('CREATE DATABASE IF NOT EXISTS inventory_system')
    cursor.execute('USE inventory_system')
    cursor.execute('''CREATE TABLE IF NOT EXISTS category_data
    (
        id
        INT
        PRIMARY
        KEY,
        category_name
        VARCHAR
                      (
        100
                      ),
        description TEXT
        )''')


def category_treeview_data():
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute('select * from category_data')
        category_record = cursor.fetchall()
        category_treeview.delete(*category_treeview.get_children())
        for record in category_record:
            category_treeview.insert('', END, values=record)
    except Exception as e:
        messagebox.showerror('Error', f'Error: {e}')
    finally:
        cursor.close()
        connection.close()


def select_category_data(event, id_entry, category_name_entry, description_text):
    index = category_treeview.selection()
    content = category_treeview.item(index)
    row = content['values']
    print(row)
    clear_category_fields(id_entry, category_name_entry, description_text, False)
    id_entry.insert(0, row[0])
    category_name_entry.insert(0, row[1])
    description_text.insert(1.0, row[2])


def add_category(category_id, category_name, description):
    if category_id == '' or category_name == '' or description == '\n':
        messagebox.showerror('Error', 'All fields are required')
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute('USE inventory_system')
        try:
            cursor.execute('select id from category_data where id=%s', (category_id,))
            if cursor.fetchone():
                messagebox.showerror('Error', 'Category ID already exists')
                return
            description = description.strip()
            cursor.execute('INSERT INTO category_data VALUES (%s,%s,%s)',
                           (category_id, category_name, description))

            connection.commit()
            category_treeview_data()
            messagebox.showinfo('Success', 'Category details added successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Error: {e}')
        finally:
            cursor.close()
            connection.close()


def clear_category_fields(id_entry, category_name_entry, description_text, check):
    id_entry.delete(0, END)
    category_name_entry.delete(0, END)
    description_text.delete(1.0, END)
    if check:
        category_treeview.selection_remove(category_treeview.selection())


def update_category(category_id, category_name, description):
    selected = category_treeview.selection()
    if not selected:
        messagebox.showerror('Error', 'Category not selected')
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        try:
            cursor.execute('USE inventory_system')
            cursor.execute('select * from category_data where id=%s', (category_id,))
            current_data = cursor.fetchone()
            current_data = current_data[1:]
            description = description.strip()

            new_data = (category_name, description)

            if current_data == new_data:
                messagebox.showinfo('Information', 'No changes detected')
                return
            cursor.execute('UPDATE category_data SET category_name=%s, description=%s WHERE id=%s',
                           (category_name, description, category_id))
            connection.commit()
            category_treeview_data()
            messagebox.showinfo('Success', 'Category details updated successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Error: {e}')
        finally:
            cursor.close()
            connection.close()


def delete_category(category_id):
    selected = category_treeview.selection()
    if not selected:
        messagebox.showerror('Error', 'Category not selected')
    else:
        result = messagebox.askyesno('Confirm', 'Do you really want to delete this category?')
        if result:
            cursor, connection = connect_database()
            if not cursor or not connection:
                return
            try:
                cursor.execute('USE inventory_system')
                cursor.execute('DELETE FROM category_data WHERE id=%s', (category_id,))
                connection.commit()
                category_treeview_data()
                messagebox.showinfo('Success', 'Category deleted successfully')
            except Exception as e:
                messagebox.showerror('Error', f'Error: {e}')
            finally:
                cursor.close()
                connection.close()


def search_category(search_option, value):
    if search_option == 'Search By':
        messagebox.showerror('Error', 'Please select a valid search option.')
        return

    if value.strip() == '':
        messagebox.showerror('Error', 'Please enter a value to search.')
        return

    search_column_map = {
        'Category ID': 'id',
        'Category Name': 'category_name',
        'Description': 'description'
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

        if column_name == 'id':
            query = f"SELECT * FROM category_data WHERE {column_name} = %s"
            cursor.execute(query, (value,))
        else:
            query = f"SELECT * FROM category_data WHERE {column_name} LIKE %s"
            cursor.execute(query, (f"%{value}%",))

        records = cursor.fetchall()

        category_treeview.delete(*category_treeview.get_children())

        if records:
            for record in records:
                category_treeview.insert('', END, values=record)
        else:
            messagebox.showinfo('No Results', 'No matching records found.')

    except Exception as e:
        messagebox.showerror('Database Error', str(e))
    finally:
        cursor.close()
        connection.close()


def show_all_categories(search_entry, search_combobox):
    category_treeview_data()
    search_entry.delete(0, END)
    search_combobox.set('Search By')


def category_form(window):
    global back_image, category_treeview

    # Main header frame
    cat_frame1 = Frame(window, height=67, width=1300, bg='#073426')
    cat_frame1.place(x=0, y=100)
    cat_frame1Label = Label(cat_frame1, text="Manage Category Details", font=("arial", 30, "bold"), bg='#073426',
                            fg='#3ac89c')
    cat_frame1Label.place(x=395, y=10)

    # Left frame for table and search
    cat_frame2 = Frame(window, height=500, width=550, bg='#073426')
    cat_frame2.place(x=0, y=170)

    # Right frame for form
    cat_frame3 = Frame(window, height=500, width=550, bg='#073426')
    cat_frame3.place(x=750, y=170)

    # Search frame
    search_frame = Frame(cat_frame2, height=70, width=550, bg='white')
    search_frame.place(x=0, y=0)
    search_combobox = ttk.Combobox(search_frame, values=('Category ID', 'Category Name', 'Description'),
                                   font=('arial', 12), state='readonly')
    search_combobox.set('Search By')
    search_combobox.grid(row=0, column=1)
    search_entry = Entry(search_frame, font=('arial', 12))
    search_entry.grid(row=0, column=2, padx=10)
    search_button = Button(search_frame, text='Search', font=('arial', 10), cursor='hand2',
                           command=lambda: search_category(search_combobox.get(), search_entry.get()))
    search_button.grid(row=0, column=3, padx=10)
    showall_button = Button(search_frame, text='Show All', font=('arial', 10), cursor='hand2',
                            command=lambda: show_all_categories(search_entry, search_combobox))
    showall_button.grid(row=0, column=4, padx=10)

    # Create a frame inside cat_frame2 to contain Treeview and scrollbars
    tree_frame = Frame(cat_frame2)
    tree_frame.place(x=0, y=30, width=550, height=470)

    # Scrollbars
    vertical_scrollbar = Scrollbar(tree_frame, orient=VERTICAL)
    horizontal_scrollbar = Scrollbar(tree_frame, orient=HORIZONTAL)

    # Treeview
    category_treeview = ttk.Treeview(tree_frame,
                                     columns=['Id', 'Category Name', 'Description'],
                                     show='headings',
                                     yscrollcommand=vertical_scrollbar.set,
                                     xscrollcommand=horizontal_scrollbar.set
                                     )

    # Configure scrollbars
    vertical_scrollbar.config(command=category_treeview.yview)
    horizontal_scrollbar.config(command=category_treeview.xview)

    # Place widgets using pack
    category_treeview.pack(side=TOP, fill=BOTH, expand=True)
    vertical_scrollbar.pack(side=LEFT, fill=Y)
    horizontal_scrollbar.pack(side=BOTTOM, fill=X)

    category_treeview.heading('Id', text='Id')
    category_treeview.heading('Category Name', text='Category Name')
    category_treeview.heading('Description', text='Description')

    category_treeview.column('Id', width=60)
    category_treeview.column('Category Name', width=180)
    category_treeview.column('Description', width=300)

    category_treeview_data()

    # Right side form
    container = LabelFrame(cat_frame3, text='Category Details', font=('times new roman', 15, 'bold'),
                           bg='white', fg='#073426', bd=2, relief=RIDGE)
    container.place(x=10, y=10, width=530, height=420)

    style_opts = {'font': ('times new roman', 12), 'bg': 'white'}
    entry_opts = {'font': ('times new roman', 12), 'relief': GROOVE, 'bd': 2, 'width': 23}

    # ID field
    Label(container, text='Id', **style_opts).place(x=20, y=30)
    id_entry = Entry(container, **entry_opts)
    id_entry.place(x=200, y=30)

    # Category Name field
    Label(container, text='Category Name', **style_opts).place(x=20, y=80)
    category_name_entry = Entry(container, **entry_opts)
    category_name_entry.place(x=200, y=80)

    # Description field
    Label(container, text='Description', **style_opts).place(x=20, y=130)
    description_text = Text(container, height=8, width=30, font=('times new roman', 12), relief=GROOVE, bd=2)
    description_text.place(x=200, y=130)

    # Buttons Frame
    button_frame = Frame(cat_frame3, bg='#073426')
    button_frame.place(x=10, y=440, width=530)

    add_btn = Button(button_frame, text='Add', font=('arial', 12, 'bold'), bg='#28a745', fg='white',
                     width=10, cursor='hand2', relief=RAISED, bd=2,
                     command=lambda: add_category(id_entry.get(), category_name_entry.get(),
                                                  description_text.get(1.0, END)))
    add_btn.grid(row=0, column=0, padx=10, pady=10)

    update_btn = Button(button_frame, text='Update', font=('arial', 12, 'bold'), bg='#ffc107', fg='white', width=10,
                        cursor='hand2', relief=RAISED, bd=2,
                        command=lambda: update_category(id_entry.get(), category_name_entry.get(),
                                                        description_text.get(1.0, END)))
    update_btn.grid(row=0, column=1, padx=10, pady=10)

    delete_btn = Button(button_frame, text='Delete', font=('arial', 12, 'bold'), bg='#dc3545', fg='white',
                        width=10, cursor='hand2', relief=RAISED, bd=2,
                        command=lambda: delete_category(id_entry.get()))
    delete_btn.grid(row=0, column=2, padx=10, pady=10)

    clear_btn = Button(button_frame, text='Clear', font=('arial', 12, 'bold'), bg='#17a2b8', fg='white', width=10,
                       cursor='hand2', relief=RAISED, bd=2,
                       command=lambda: clear_category_fields(id_entry, category_name_entry, description_text, True))
    clear_btn.grid(row=0, column=3, padx=10, pady=10)

    # Bind treeview selection
    category_treeview.bind('<ButtonRelease-1>',
                           lambda event: select_category_data(event, id_entry, category_name_entry, description_text))

    def forget_frames1():
        cat_frame1.place_forget()
        cat_frame2.place_forget()
        cat_frame3.place_forget()

    back_button = Button(cat_frame1, text='<-Back', font=('arial', 20), bg='white', fg='black', bd=0, cursor='hand2',
                         command=lambda: forget_frames1())
    back_button.place(x=0, y=20)

    create_category_table()