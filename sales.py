import os
import time
from tkinter import *
from tkinter import ttk, messagebox


def load_bill_data(treeview):
    treeview.delete(*treeview.get_children())
    if not os.path.exists('bills'):
        os.makedirs('bills')
    for file in os.listdir('bills'):
        if file.endswith('.txt'):
            treeview.insert('', END, values=(file,))


def display_bill_content(event, treeview, text_widget):
    selected = treeview.focus()
    if selected:
        bill_file = treeview.item(selected)['values'][0]
        with open(os.path.join('bills', bill_file), 'r') as f:
            content = f.read()
        text_widget.delete(1.0, END)
        text_widget.insert(END, content)


def delete_old_bills():
    bill_dir = 'bills'
    if not os.path.exists(bill_dir):
        os.makedirs(bill_dir)
        return
    now = time.time()
    for filename in os.listdir(bill_dir):
        file_path = os.path.join(bill_dir, filename)
        if os.path.isfile(file_path) and filename.endswith('.txt'):
            file_time = os.path.getmtime(file_path)
            if now - file_time > 86400:  # 24 hours in seconds
                os.remove(file_path)


def customer_bills_ui(window):
    # === Theme Colors ===
    dark_green = '#073426'
    teal = '#3ac89c'
    white = 'white'

    # === Header Frame ===
    top_frame = Frame(window, height=67, width=1300, bg=dark_green)
    top_frame.place(x=0, y=100)
    Label(top_frame, text="View Customer Bills", font=("arial", 26, "bold"), bg=dark_green, fg=teal).place(x=450, y=10)
    Button(top_frame, text="<-Back", font=('arial', 16), bg='white', fg='black', bd=0, cursor='hand2',
           command=lambda: [top_frame.place_forget(), left_frame.place_forget(), right_frame.place_forget()]
           ).place(x=5, y=20)

    # === Left Frame ===
    left_frame = Frame(window, height=530, width=550, bg=dark_green)
    left_frame.place(x=0, y=160)

    Label(left_frame, text="All Bills", font=('arial', 16, 'bold'), bg=dark_green, fg=white).place(x=160, y=0)

    Label(left_frame, text="Invoice No.", font=('arial', 12, 'bold'), bg=dark_green, fg=white).place(x=20, y=35)
    invoice_entry = Entry(left_frame, font=('arial', 12), width=20)
    invoice_entry.place(x=130, y=35)

    # Treeview setup
    tree_frame = Frame(left_frame)
    tree_frame.place(x=20, y=70, width=370, height=320)

    scroll_y = Scrollbar(tree_frame, orient=VERTICAL)
    scroll_x = Scrollbar(tree_frame, orient=HORIZONTAL)

    bill_treeview = ttk.Treeview(tree_frame, columns=('Bill File',), show='headings',
                                  yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
    scroll_y.config(command=bill_treeview.yview)
    scroll_y.pack(side=RIGHT, fill=Y)
    scroll_x.config(command=bill_treeview.xview)
    scroll_x.pack(side=BOTTOM, fill=X)

    bill_treeview.heading('Bill File', text='Invoice Files')
    bill_treeview.column('Bill File', width=350)
    bill_treeview.pack(fill=BOTH, expand=1)

    # Load and cleanup
    delete_old_bills()
    load_bill_data(bill_treeview)

    def show_all_invoices():
        invoice_entry.delete(0, END)
        load_bill_data(bill_treeview)
        bill_text.delete(1.0, END)

    # Search function
    def search_invoice():
        query = invoice_entry.get().strip().lower()
        if not query:
            messagebox.showerror("Error", "Enter invoice text to search")
            return

        # Clear current Treeview
        bill_treeview.delete(*bill_treeview.get_children())

        found = False
        for file in os.listdir('bills'):
            if file.endswith('.txt') and query in file.lower():
                bill_treeview.insert('', END, values=(file,))
                found = True

        if not found:
            messagebox.showinfo("Not Found", "No matching invoices found")

    Button(left_frame, text="Search", font=('arial', 11, 'bold'), bg='#28a745', fg='white',
           command=search_invoice, width=10).place(x=80, y=410)
    Button(left_frame, text="Show All", font=('arial', 11, 'bold'), bg='#17a2b8', fg='white',
           command=show_all_invoices, width=10).place(x=150, y=445)

    Button(left_frame, text="Clear", font=('arial', 11, 'bold'), bg='#dc3545', fg='white',
           command=lambda: [invoice_entry.delete(0, END), bill_text.delete(1.0, END)],
           width=10).place(x=220, y=410)

    # === Right Frame ===
    right_frame = Frame(window, height=500, width=550, bg=dark_green)
    right_frame.place(x=750, y=160)

    Label(right_frame, text="Customer Bill Area", font=('arial', 16, 'bold'), bg=dark_green, fg=white).place(x=170, y=0)

    bill_text = Text(right_frame, font=("Courier", 11), bg="white", fg="black", relief=RIDGE, bd=2)
    bill_text.place(x=20, y=40, width=480, height=450)

    # Treeview selection event
    bill_treeview.bind('<ButtonRelease-1>', lambda event: display_bill_content(event, bill_treeview, bill_text))
