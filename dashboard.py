import time
from tkinter import *
from tkinter import ttk
from tkinter.ttk import Combobox
from tkcalendar import DateEntry
import pymysql
import os
from employees import employee_form, connect_database
from supplier import supplier_form
from category import category_form
from product import product_form
from sales import customer_bills_ui
import signup
from tkinter import messagebox

#Functionality

def logout():
    result = messagebox.askyesno('Logout', 'Are you sure you want to logout?')
    if result:
        try:
            window.withdraw()  # Hide the current window first
            window.quit()      # Stop the mainloop
            signup.main()      # Start the login application
        except Exception as e:
            messagebox.showerror("Error", f"Logout failed: {str(e)}")
            window.deiconify()  # Show the window again if error occurs

def home_application():
    # Destroy any form frames that might be open
    for child in window.winfo_children():
        if hasattr(child, 'winfo_class') and child.winfo_class() == 'Frame':
            # Don't destroy the main menu frame (leftframe) or the stats frames
            if child not in [leftframe, totalemp_frame, totalsupplier_frame,
                           totalcategory_frame, totalproduct_frame, totalsales_frame]:
                child.destroy()

def update():
    cursor,connection=connect_database()
    if not cursor or not connection:
        return
    cursor.execute('use inventory_system')
    cursor.execute('select * from employee_data')
    emp_records = cursor.fetchall()
    countempLabel.config(text=len(emp_records))

    cursor.execute('select * from supplier_data')
    sup_records = cursor.fetchall()
    countsupplierLabel.config(text=len(sup_records))

    cursor.execute('select * from category_data')
    category_records = cursor.fetchall()
    countcategoryLabel.config(text=len(category_records))

    cursor.execute('select * from product_data')
    product_records = cursor.fetchall()
    countproductLabel.config(text=len(product_records))

    bill_count = len([file for file in os.listdir('bills') if file.endswith('.txt')])
    countsalesLabel.config(text=f"{bill_count}")

    current_date_time=time.strftime('%I:%M:%S %p on %A, %B %d, %Y')
    subtitleLabel.config(text=f'\t\tSwagatham\t\t\t\t\t\t {current_date_time}')
    subtitleLabel.after(1000, update)



window = Tk()
window.title('Dashboard')
window.geometry('1270x668+0+0')
window.config(bg='#073426')
# noinspection PyTypeChecker
window.resizable(0,0)
titleLabel = Label(window, text='Inventory Management system',font=('',40,'bold'),bg='#041914',fg= '#3ac89c',relief="solid")
titleLabel.place(x=0, y=0,relwidth=1)
logoutbutton = Button(window, text='Logout', font=('helvetica 20 bold',20),bg='#03110d',fg='#FFD700',command=logout)
logoutbutton.place(x=1120,y=10,)
subtitleLabel=Label(window,text='Swagatham\t\t Date:17-05-2025\t\t Time: 12:36:17 pm',font=('times new roman',15),bg='#1e232a',fg='white')
subtitleLabel.place(x=0,y=70,relwidth=1)

leftframe=Frame(window,bg='#237641')
leftframe.place(x=550,y=170,width=200,height=360)
menuLabel=Label(leftframe,text='Menu',font=('helvetica 20 bold',20),bg='#041914',fg='#FFD700')
menuLabel.pack(fill=X)

employee_button=Button(leftframe,text='Employee',font=('times new roman',20,'bold'),bg='#1e232a',fg='white',command=lambda:employee_form(window))
# noinspection PyTypeChecker
employee_button.pack(fill=X)

supplier_button=Button(leftframe,text='Supplier',font=('times new roman',20,'bold'),bg='#1e232a',fg='white',command=lambda:supplier_form(window))
supplier_button.pack(fill=X)

category_button=Button(leftframe,text='Category',font=('times new roman',20,'bold'),bg='#1e232a',fg='white',command=lambda:category_form(window))
category_button.pack(fill=X)

product_button=Button(leftframe,text='Product',font=('times new roman',20,'bold'),bg='#1e232a',fg='white',command=lambda:product_form(window))
product_button.pack(fill=X)

sales_button=Button(leftframe,text='Sales',font=('times new roman',20,'bold'),bg='#1e232a',fg='white',command=lambda:customer_bills_ui(window))
sales_button.pack(fill=X)


home_button=Button(leftframe,text='Home',font=('times new roman',20,'bold'),bg='#1e232a',fg='white',command=home_application)
home_button.pack(fill=X)

totalemp_frame=Frame(window,bg='#041914',bd=3,relief=RIDGE)
totalemp_frame.place(x=50,y=200,height=150,width=200)
totalempLabel=Label(totalemp_frame,text='Total Employee',font=('times new roman',20),bg='#073426',fg='white')
totalempLabel.place(x=0,y=10,relwidth=1)
countempframe=Frame(totalemp_frame,bg='#041914',relief=RIDGE)
countempframe.place(x=70,y=70,height=50,width=50)
countempLabel=Label(countempframe,text='0',font=('times new roman',20),bg='#073426',fg='white')
countempLabel.place(x=0,y=0,height=50,width=50)

totalsupplier_frame=Frame(window,bg='#041914',bd=3,relief=RIDGE)
totalsupplier_frame.place(x=50,y=400,height=150,width=200)
totalsupplierLabel=Label(totalsupplier_frame,text='Total Suppliers',font=('times new roman',20),bg='#073426',fg='white')
totalsupplierLabel.place(x=0,y=10,relwidth=1)
countsupplierframe=Frame(totalsupplier_frame,bg='#041914',relief=RIDGE)
countsupplierframe.place(x=70,y=70,height=50,width=50)
countsupplierLabel=Label(countsupplierframe,text='0',font=('times new roman',20),bg='#073426',fg='white')
countsupplierLabel.place(x=0,y=0,height=50,width=50)

totalcategory_frame=Frame(window,bg='#041914',bd=3,relief=RIDGE)
totalcategory_frame.place(x=300,y=300,height=150,width=200)

totalcategoryLabel=Label(totalcategory_frame,text='Total Categories',font=('times new roman',20),bg='#073426',fg='white')
totalcategoryLabel.place(x=0,y=10,relwidth=1)
countcategoryframe=Frame(totalcategory_frame,bg='#041914',relief=RIDGE)
countcategoryframe.place(x=70,y=70,height=50,width=50)
countcategoryLabel=Label(countcategoryframe,text='0',font=('times new roman',20),bg='#073426',fg='white')
countcategoryLabel.place(x=0,y=0,height=50,width=50)

totalproduct_frame=Frame(window,bg='#041914',bd=3,relief=RIDGE)
totalproduct_frame.place(x=800,y=200,height=150,width=400)
totalproductLabel=Label(totalproduct_frame,text='Total Products',font=('times new roman',20),bg='#073426',fg='white')
totalproductLabel.place(x=0,y=10,relwidth=1)
countproductframe=Frame(totalproduct_frame,bg='#041914',relief=RIDGE)
countproductframe.place(x=160,y=70,height=50,width=50)
countproductLabel=Label(countproductframe,text='0',font=('times new roman',20),bg='#073426',fg='white')
countproductLabel.place(x=0,y=0,height=50,width=50)

totalsales_frame=Frame(window,bg='#041914',bd=3,relief=RIDGE)
totalsales_frame.place(x=800,y=400,height=150,width=400)
totalsalesLabel=Label(totalsales_frame,text='Total Sales',font=('times new roman',20),bg='#073426',fg='white')
totalsalesLabel.place(x=0,y=10,relwidth=1)
countsalesframe=Frame(totalsales_frame,bg='#041914',relief=RIDGE)
countsalesframe.place(x=160,y=70,height=50,width=50)
countsalesLabel=Label(countsalesframe,text='0',font=('times new roman',20),bg='#073426',fg='white')
countsalesLabel.place(x=0,y=0,height=50,width=50)

update()

window.mainloop()