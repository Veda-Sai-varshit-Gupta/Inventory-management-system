import tkinter as tk
from tkinter import *
from tkinter import ttk, messagebox, scrolledtext, Button
from datetime import datetime
import random
import os
import signup


class StockAppInventory:
    def __init__(self, root):
        self.root = root
        self.root.title("StockApp-Inventory")
        self.root.geometry("1400x900")
        self.root.configure(bg='#2d5a3d')

        # Data storage
        self.products = [
            {"id": 1, "name": "iPhone", "price": 23000, "quantity": 38},
            {"id": 2, "name": "Resistor", "price": 5, "quantity": 1000},
            {"id": 5, "name": "Stethoscope", "price": 2500, "quantity": 50}
        ]

        self.cart_items = []
        self.calculator_display = ""

        self.setup_ui()

    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.root, bg='#2d5a3d')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left Panel - All Products
        self.setup_products_panel(main_frame)

        # Center Panel - Customer Details and Calculator
        self.setup_center_panel(main_frame)

        # Right Panel - Customer Billing Area
        self.setup_billing_panel(main_frame)

    def logout(self):

        result = messagebox.askyesno('Logout', 'Are you sure you want to logout?')
        if result:
            try:
                self.root.withdraw()  # Hide the current window first
                self.root.quit()  # Stop the mainloop
                signup.main()  # Start the login application
            except Exception as e:
                messagebox.showerror("Error", f"Logout failed: {str(e)}")
                self.root.deiconify()  # Show the window again if error occurs

    def setup_products_panel(self, parent):
        # Products frame
        products_frame = tk.Frame(parent, bg='#3d6b4d', relief=tk.RAISED, bd=2)
        products_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # Title
        logout_button = Button(products_frame,text="Logout",command=self.logout)
        logout_button.place(x=10,y=10)

        title_label = tk.Label(products_frame, text="All Products",
                               font=('Arial', 16, 'bold'), fg='white', bg='#3d6b4d')
        title_label.pack(pady=10)

        # Product Name label
        name_label = tk.Label(products_frame, text="Product Name",
                              font=('Arial', 12, 'bold'), fg='white', bg='#3d6b4d')
        name_label.pack(anchor='w', padx=20)

        # Search section
        search_frame = tk.Frame(products_frame, bg='#3d6b4d')
        search_frame.pack(fill=tk.X, padx=20, pady=5)

        self.search_entry = tk.Entry(search_frame, font=('Arial', 10), width=30)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 5))

        search_btn = tk.Button(search_frame, text="Search", bg='#4d7b5d', fg='white',
                               font=('Arial', 10, 'bold'), command=self.search_products)
        search_btn.pack(side=tk.LEFT, padx=5)

        show_all_btn = tk.Button(search_frame, text="Show All", bg='#4d7b5d', fg='white',
                                 font=('Arial', 10, 'bold'), command=self.show_all_products)
        show_all_btn.pack()

        # Products list frame
        list_frame = tk.Frame(products_frame, bg='#3d6b4d')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Scrollable frame for products
        canvas = tk.Canvas(list_frame, bg='#3d6b4d', highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        self.products_scroll_frame = tk.Frame(canvas, bg='#3d6b4d')

        self.products_scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.products_scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Add New Product section
        new_product_frame = tk.Frame(products_frame, bg='#3d6b4d')
        new_product_frame.pack(fill=tk.X, padx=20, pady=10)

        new_product_label = tk.Label(new_product_frame, text="Add New Product",
                                     font=('Arial', 12, 'bold'), fg='white', bg='#3d6b4d')
        new_product_label.pack(anchor='w')

        # Input fields for new product
        input_frame = tk.Frame(new_product_frame, bg='#3d6b4d')
        input_frame.pack(fill=tk.X, pady=5)

        # First row
        row1 = tk.Frame(input_frame, bg='#3d6b4d')
        row1.pack(fill=tk.X, pady=2)

        self.new_id_entry = tk.Entry(row1, font=('Arial', 10), width=15)
        self.new_id_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.new_id_entry.insert(0, "ID")

        self.new_name_entry = tk.Entry(row1, font=('Arial', 10), width=15)
        self.new_name_entry.pack(side=tk.LEFT)
        self.new_name_entry.insert(0, "Name")

        # Second row
        row2 = tk.Frame(input_frame, bg='#3d6b4d')
        row2.pack(fill=tk.X, pady=2)

        self.new_price_entry = tk.Entry(row2, font=('Arial', 10), width=15)
        self.new_price_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.new_price_entry.insert(0, "Price")

        self.new_quantity_entry = tk.Entry(row2, font=('Arial', 10), width=15)
        self.new_quantity_entry.pack(side=tk.LEFT)
        self.new_quantity_entry.insert(0, "Quantity")

        # Buttons
        btn_frame = tk.Frame(input_frame, bg='#3d6b4d')
        btn_frame.pack(fill=tk.X, pady=5)

        add_btn = tk.Button(btn_frame, text="Add Product", bg='#d9534f', fg='white',
                            font=('Arial', 10, 'bold'), command=self.add_new_product)
        add_btn.pack(side=tk.LEFT, padx=(0, 5))

        delete_btn = tk.Button(btn_frame, text="Delete", bg='#5cb85c', fg='white',
                               font=('Arial', 10, 'bold'), command=self.delete_product)
        delete_btn.pack(side=tk.LEFT)

        self.refresh_products_list()

    def setup_center_panel(self, parent):
        center_frame = tk.Frame(parent, bg='#2d5a3d')
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Customer Details
        customer_frame = tk.Frame(center_frame, bg='#3d6b4d', relief=tk.RAISED, bd=2)
        customer_frame.pack(fill=tk.X, pady=(0, 10))

        customer_title = tk.Label(customer_frame, text="Customer Details",
                                  font=('Arial', 16, 'bold'), fg='white', bg='#3d6b4d')
        customer_title.pack(pady=10)

        # Customer input fields
        customer_input_frame = tk.Frame(customer_frame, bg='#3d6b4d')
        customer_input_frame.pack(fill=tk.X, padx=20, pady=10)

        # Name and Contact fields
        fields_frame = tk.Frame(customer_input_frame, bg='#3d6b4d')
        fields_frame.pack(fill=tk.X)

        name_frame = tk.Frame(fields_frame, bg='#3d6b4d')
        name_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        tk.Label(name_frame, text="Name", font=('Arial', 10), fg='white', bg='#3d6b4d').pack(anchor='w')
        self.customer_name_entry = tk.Entry(name_frame, font=('Arial', 10))
        self.customer_name_entry.pack(fill=tk.X)
        self.customer_name_entry.insert(0, "gv")
        self.customer_name_entry.bind('<KeyRelease>', self.update_customer_info)

        contact_frame = tk.Frame(fields_frame, bg='#3d6b4d')
        contact_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True)

        tk.Label(contact_frame, text="Contact No.", font=('Arial', 10), fg='white', bg='#3d6b4d').pack(anchor='w')
        self.customer_contact_entry = tk.Entry(contact_frame, font=('Arial', 10))
        self.customer_contact_entry.pack(fill=tk.X)
        self.customer_contact_entry.insert(0, "6300982451")
        self.customer_contact_entry.bind('<KeyRelease>', self.update_customer_info)

        # Calculator
        calc_frame = tk.Frame(center_frame, bg='#3d6b4d', relief=tk.RAISED, bd=2)
        calc_frame.pack(fill=tk.BOTH, expand=True)

        calc_title = tk.Label(calc_frame, text="Calculator",
                              font=('Arial', 16, 'bold'), fg='white', bg='#3d6b4d')
        calc_title.pack(pady=10)

        # Calculator display
        self.calc_display = tk.Entry(calc_frame, font=('Arial', 14), justify='right', state='readonly')
        self.calc_display.pack(fill=tk.X, padx=20, pady=10)

        # Calculator buttons
        calc_buttons_frame = tk.Frame(calc_frame, bg='#3d6b4d')
        calc_buttons_frame.pack(padx=20, pady=10)

        # Button layout
        buttons = [
            ['7', '8', '9', '+'],
            ['4', '5', '6', '-'],
            ['1', '2', '3', '*'],
            ['Ans', 'Clear', '0', '/']
        ]

        for i, row in enumerate(buttons):
            button_row = tk.Frame(calc_buttons_frame, bg='#3d6b4d')
            button_row.pack(pady=2)
            for j, btn_text in enumerate(row):
                if btn_text == 'Clear':
                    btn_color = '#d9534f'
                elif btn_text == 'Ans':
                    btn_color = '#5cb85c'
                else:
                    btn_color = '#4d7b5d'

                btn = tk.Button(button_row, text=btn_text, width=8, height=2,
                                bg=btn_color, fg='white', font=('Arial', 12, 'bold'),
                                command=lambda x=btn_text: self.calculator_click(x))
                btn.pack(side=tk.LEFT, padx=2)

        # Manual add to cart section
        manual_frame = tk.Frame(center_frame, bg='#3d6b4d', relief=tk.RAISED, bd=2)
        manual_frame.pack(fill=tk.X, pady=(10, 0))

        # Input fields
        manual_input_frame = tk.Frame(manual_frame, bg='#3d6b4d')
        manual_input_frame.pack(fill=tk.X, padx=20, pady=10)

        # Labels
        labels_frame = tk.Frame(manual_input_frame, bg='#3d6b4d')
        labels_frame.pack(fill=tk.X, pady=(0, 5))

        tk.Label(labels_frame, text="Product Name", font=('Arial', 10), fg='white', bg='#3d6b4d').pack(side=tk.LEFT,
                                                                                                       padx=(0, 80))
        tk.Label(labels_frame, text="Price", font=('Arial', 10), fg='white', bg='#3d6b4d').pack(side=tk.LEFT,
                                                                                                padx=(0, 85))
        tk.Label(labels_frame, text="Quantity", font=('Arial', 10), fg='white', bg='#3d6b4d').pack(side=tk.LEFT,
                                                                                                   padx=(0, 50))
        tk.Label(labels_frame, text="In stock 0", font=('Arial', 10), fg='white', bg='#3d6b4d').pack(side=tk.RIGHT)

        # Input fields
        inputs_frame = tk.Frame(manual_input_frame, bg='#3d6b4d')
        inputs_frame.pack(fill=tk.X, pady=5)

        self.manual_product_entry = tk.Entry(inputs_frame, font=('Arial', 10), width=15)
        self.manual_product_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.manual_product_entry.insert(0, "Product name")

        self.manual_price_entry = tk.Entry(inputs_frame, font=('Arial', 10), width=12)
        self.manual_price_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.manual_price_entry.insert(0, "Price")

        self.manual_quantity_entry = tk.Entry(inputs_frame, font=('Arial', 10), width=12)
        self.manual_quantity_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.manual_quantity_entry.insert(0, "Quantity")

        # Buttons
        clear_btn = tk.Button(inputs_frame, text="Clear", bg='#d9534f', fg='white',
                              font=('Arial', 10, 'bold'), command=self.clear_manual_fields)
        clear_btn.pack(side=tk.LEFT, padx=5)

        add_to_cart_btn = tk.Button(inputs_frame, text="Add to Cart", bg='#5cb85c', fg='white',
                                    font=('Arial', 10, 'bold'), command=self.add_to_cart_manual)
        add_to_cart_btn.pack(side=tk.RIGHT)

    def setup_billing_panel(self, parent):
        billing_frame = tk.Frame(parent, bg='#3d6b4d', relief=tk.RAISED, bd=2)
        billing_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # Title
        title_label = tk.Label(billing_frame, text="Customer Billing Area",
                               font=('Arial', 16, 'bold'), fg='white', bg='#3d6b4d')
        title_label.pack(pady=10)

        # Store info
        store_info = tk.Label(billing_frame, text="StockApp-Inventory\nPhone No. 9905812734, Hyderabad, 210078",
                              font=('Arial', 10), fg='white', bg='#3d6b4d', justify=tk.CENTER)
        store_info.pack(pady=5)

        # Customer info display
        customer_info_frame = tk.Frame(billing_frame, bg='#3d6b4d')
        customer_info_frame.pack(fill=tk.X, padx=20, pady=10)

        self.customer_info_display = tk.Label(customer_info_frame,
                                              text="Customer Name: gv\nPhone no: 6300982451\nBill no: 20212223406\nDate: 12/06/2025",
                                              font=('Arial', 10), fg='white', bg='#3d6b4d', justify=tk.LEFT)
        self.customer_info_display.pack(anchor='w')

        # My Cart Products
        self.cart_title_label = tk.Label(billing_frame, text="My Cart Products: 2",
                                         font=('Arial', 12, 'bold'), fg='white', bg='#3d6b4d')
        self.cart_title_label.pack(anchor='w', padx=20, pady=(10, 5))

        # Cart items frame
        cart_frame = tk.Frame(billing_frame, bg='#3d6b4d')
        cart_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # Cart canvas for scrolling
        cart_canvas = tk.Canvas(cart_frame, bg='#3d6b4d', highlightthickness=0)
        cart_scrollbar = ttk.Scrollbar(cart_frame, orient="vertical", command=cart_canvas.yview)
        self.cart_scroll_frame = tk.Frame(cart_canvas, bg='#3d6b4d')

        self.cart_scroll_frame.bind(
            "<Configure>",
            lambda e: cart_canvas.configure(scrollregion=cart_canvas.bbox("all"))
        )

        cart_canvas.create_window((0, 0), window=self.cart_scroll_frame, anchor="nw")
        cart_canvas.configure(yscrollcommand=cart_scrollbar.set)

        cart_canvas.pack(side="left", fill="both", expand=True)
        cart_scrollbar.pack(side="right", fill="y")

        # Initialize cart with default items
        self.cart_items = [
            {"name": "iPhone", "price": 23000, "quantity": 1},
            {"name": "Resistor", "price": 5, "quantity": 1}
        ]

        # Billing summary
        summary_frame = tk.Frame(billing_frame, bg='#3d6b4d')
        summary_frame.pack(fill=tk.X, padx=20, pady=10)

        # Summary labels
        summary_row1 = tk.Frame(summary_frame, bg='#3d6b4d')
        summary_row1.pack(fill=tk.X, pady=2)

        tk.Label(summary_row1, text="Bill Amount", font=('Arial', 10, 'bold'), fg='white', bg='#3d6b4d').pack(
            side=tk.LEFT)
        tk.Label(summary_row1, text="Discount", font=('Arial', 10, 'bold'), fg='white', bg='#3d6b4d').pack(side=tk.LEFT,
                                                                                                           padx=(50, 0))
        tk.Label(summary_row1, text="Net Pay", font=('Arial', 10, 'bold'), fg='white', bg='#3d6b4d').pack(side=tk.RIGHT)

        summary_row2 = tk.Frame(summary_frame, bg='#3d6b4d')
        summary_row2.pack(fill=tk.X, pady=2)

        self.bill_amount_label = tk.Label(summary_row2, text="₹23005.00", font=('Arial', 12, 'bold'), fg='white',
                                          bg='#3d6b4d')
        self.bill_amount_label.pack(side=tk.LEFT)

        self.discount_label = tk.Label(summary_row2, text="5%", font=('Arial', 12, 'bold'), fg='white', bg='#3d6b4d')
        self.discount_label.pack(side=tk.LEFT, padx=(70, 0))

        self.net_pay_label = tk.Label(summary_row2, text="₹21854.75", font=('Arial', 12, 'bold'), fg='white',
                                      bg='#3d6b4d')
        self.net_pay_label.pack(side=tk.RIGHT)

        # Action buttons
        action_frame = tk.Frame(billing_frame, bg='#3d6b4d')
        action_frame.pack(fill=tk.X, padx=20, pady=10)

        print_btn = tk.Button(action_frame, text="🖨 Print", bg='#4d7b5d', fg='white',
                              font=('Arial', 10, 'bold'), command=self.print_bill)
        print_btn.pack(side=tk.LEFT, padx=(0, 5))

        clear_all_btn = tk.Button(action_frame, text="Clear All", bg='#d9534f', fg='white',
                                  font=('Arial', 10, 'bold'), command=self.clear_all_cart)
        clear_all_btn.pack(side=tk.LEFT, padx=5)

        generate_btn = tk.Button(action_frame, text="📄 Generate", bg='#5cb85c', fg='white',
                                 font=('Arial', 10, 'bold'), command=self.generate_bill)
        generate_btn.pack(side=tk.RIGHT)

        self.refresh_cart_display()

    def refresh_products_list(self):
        # Clear existing product widgets
        for widget in self.products_scroll_frame.winfo_children():
            widget.destroy()

        for product in self.products:
            product_frame = tk.Frame(self.products_scroll_frame, bg='#4d7b5d', relief=tk.RAISED, bd=1)
            product_frame.pack(fill=tk.X, pady=2)

            # Product info
            info_frame = tk.Frame(product_frame, bg='#4d7b5d')
            info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=5)

            name_label = tk.Label(info_frame, text=product["name"], font=('Arial', 11, 'bold'),
                                  fg='white', bg='#4d7b5d')
            name_label.pack(anchor='w')

            details_label = tk.Label(info_frame, text=f"ID: {product['id']}",
                                     font=('Arial', 9), fg='white', bg='#4d7b5d')
            details_label.pack(anchor='w')

            price_label = tk.Label(info_frame, text=f"₹{product['price']}",
                                   font=('Arial', 10, 'bold'), fg='white', bg='#4d7b5d')
            price_label.pack(anchor='w')

            # Quantity and add button
            qty_frame = tk.Frame(product_frame, bg='#4d7b5d')
            qty_frame.pack(side=tk.RIGHT, padx=10, pady=5)

            qty_label = tk.Label(qty_frame, text=f"Qty: {product['quantity']}",
                                 font=('Arial', 9), fg='white', bg='#4d7b5d')
            qty_label.pack()

            add_btn = tk.Button(qty_frame, text="+", font=('Arial', 14, 'bold'),
                                bg='#5cb85c', fg='white', width=3, height=1,
                                command=lambda p=product: self.add_to_cart(p))
            add_btn.pack(pady=2)

    def search_products(self):
        search_term = self.search_entry.get().lower()
        if not search_term:
            self.show_all_products()
            return

        # Clear existing product widgets
        for widget in self.products_scroll_frame.winfo_children():
            widget.destroy()

        filtered_products = [p for p in self.products if search_term in p["name"].lower()]

        for product in filtered_products:
            product_frame = tk.Frame(self.products_scroll_frame, bg='#4d7b5d', relief=tk.RAISED, bd=1)
            product_frame.pack(fill=tk.X, pady=2)

            # Product info
            info_frame = tk.Frame(product_frame, bg='#4d7b5d')
            info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=5)

            name_label = tk.Label(info_frame, text=product["name"], font=('Arial', 11, 'bold'),
                                  fg='white', bg='#4d7b5d')
            name_label.pack(anchor='w')

            details_label = tk.Label(info_frame, text=f"ID: {product['id']}",
                                     font=('Arial', 9), fg='white', bg='#4d7b5d')
            details_label.pack(anchor='w')

            price_label = tk.Label(info_frame, text=f"₹{product['price']}",
                                   font=('Arial', 10, 'bold'), fg='white', bg='#4d7b5d')
            price_label.pack(anchor='w')

            # Quantity and add button
            qty_frame = tk.Frame(product_frame, bg='#4d7b5d')
            qty_frame.pack(side=tk.RIGHT, padx=10, pady=5)

            qty_label = tk.Label(qty_frame, text=f"Qty: {product['quantity']}",
                                 font=('Arial', 9), fg='white', bg='#4d7b5d')
            qty_label.pack()

            add_btn = tk.Button(qty_frame, text="+", font=('Arial', 14, 'bold'),
                                bg='#5cb85c', fg='white', width=3, height=1,
                                command=lambda p=product: self.add_to_cart(p))
            add_btn.pack(pady=2)

    def show_all_products(self):
        self.search_entry.delete(0, tk.END)
        self.refresh_products_list()

    def add_new_product(self):
        try:
            product_id = int(self.new_id_entry.get()) if self.new_id_entry.get() != "ID" else 0
            name = self.new_name_entry.get() if self.new_name_entry.get() != "Name" else ""
            price = float(self.new_price_entry.get()) if self.new_price_entry.get() != "Price" else 0
            quantity = int(self.new_quantity_entry.get()) if self.new_quantity_entry.get() != "Quantity" else 0

            if not name or product_id == 0:
                messagebox.showerror("Error", "Please fill all fields properly")
                return

            # Check if ID already exists
            if any(p["id"] == product_id for p in self.products):
                messagebox.showerror("Error", "Product ID already exists")
                return

            new_product = {"id": product_id, "name": name, "price": price, "quantity": quantity}
            self.products.append(new_product)

            # Clear fields
            self.new_id_entry.delete(0, tk.END)
            self.new_id_entry.insert(0, "ID")
            self.new_name_entry.delete(0, tk.END)
            self.new_name_entry.insert(0, "Name")
            self.new_price_entry.delete(0, tk.END)
            self.new_price_entry.insert(0, "Price")
            self.new_quantity_entry.delete(0, tk.END)
            self.new_quantity_entry.insert(0, "Quantity")

            self.refresh_products_list()
            messagebox.showinfo("Success", "Product added successfully")

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values")

    def delete_product(self):
        try:
            product_id = int(self.new_id_entry.get()) if self.new_id_entry.get() != "ID" else 0
            if product_id == 0:
                messagebox.showerror("Error", "Please enter Product ID to delete")
                return

            # Find and remove product
            for i, product in enumerate(self.products):
                if product["id"] == product_id:
                    del self.products[i]
                    self.refresh_products_list()
                    messagebox.showinfo("Success", "Product deleted successfully")
                    return

            messagebox.showerror("Error", "Product ID not found")

        except ValueError:
            messagebox.showerror("Error", "Please enter valid Product ID")

    def calculator_click(self, value):
        if value == "Clear":
            self.calculator_display = ""
            self.calc_display.config(state='normal')
            self.calc_display.delete(0, tk.END)
            self.calc_display.config(state='readonly')
        elif value == "Ans":
            try:
                result = eval(self.calculator_display)
                self.calculator_display = str(result)
                self.calc_display.config(state='normal')
                self.calc_display.delete(0, tk.END)
                self.calc_display.insert(0, self.calculator_display)
                self.calc_display.config(state='readonly')
            except:
                self.calc_display.config(state='normal')
                self.calc_display.delete(0, tk.END)
                self.calc_display.insert(0, "Error")
                self.calc_display.config(state='readonly')
                self.calculator_display = ""
        else:
            self.calculator_display += value
            self.calc_display.config(state='normal')
            self.calc_display.delete(0, tk.END)
            self.calc_display.insert(0, self.calculator_display)
            self.calc_display.config(state='readonly')

    def clear_manual_fields(self):
        self.manual_product_entry.delete(0, tk.END)
        self.manual_product_entry.insert(0, "Product name")
        self.manual_price_entry.delete(0, tk.END)
        self.manual_price_entry.insert(0, "Price")
        self.manual_quantity_entry.delete(0, tk.END)
        self.manual_quantity_entry.insert(0, "Quantity")

    def add_to_cart_manual(self):
        try:
            name = self.manual_product_entry.get() if self.manual_product_entry.get() != "Product name" else ""
            price = float(self.manual_price_entry.get()) if self.manual_price_entry.get() != "Price" else 0
            quantity = int(
                self.manual_quantity_entry.get()) if self.manual_quantity_entry.get() != "Quantity" else 0

            if not name or price == 0 or quantity == 0:
                messagebox.showerror("Error", "Please fill all fields properly")
                return

            # Check if item already exists in cart
            for item in self.cart_items:
                if item["name"].lower() == name.lower():
                    item["quantity"] += quantity
                    self.refresh_cart_display()
                    self.clear_manual_fields()
                    return

            # Add new item to cart
            cart_item = {"name": name, "price": price, "quantity": quantity}
            self.cart_items.append(cart_item)

            self.refresh_cart_display()
            self.clear_manual_fields()

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values")

    def add_to_cart(self, product):
        # Check if product already exists in cart
        for item in self.cart_items:
            if item["name"] == product["name"]:
                item["quantity"] += 1
                self.refresh_cart_display()
                return

        # Add new item to cart
        cart_item = {"name": product["name"], "price": product["price"], "quantity": 1}
        self.cart_items.append(cart_item)
        self.refresh_cart_display()

    def refresh_cart_display(self):
        # Clear existing cart widgets
        for widget in self.cart_scroll_frame.winfo_children():
            widget.destroy()

        # Update cart title
        self.cart_title_label.config(text=f"My Cart Products: {len(self.cart_items)}")

        for i, item in enumerate(self.cart_items):
            item_frame = tk.Frame(self.cart_scroll_frame, bg='#4d7b5d', relief=tk.RAISED, bd=1)
            item_frame.pack(fill=tk.X, pady=2)

            # Item info
            info_frame = tk.Frame(item_frame, bg='#4d7b5d')
            info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=5)

            name_label = tk.Label(info_frame, text=item["name"], font=('Arial', 11, 'bold'),
                                  fg='white', bg='#4d7b5d')
            name_label.pack(anchor='w')

            price_label = tk.Label(info_frame, text=f"₹{item['price']} × {item['quantity']}",
                                   font=('Arial', 9), fg='white', bg='#4d7b5d')
            price_label.pack(anchor='w')

            # Total and remove button
            action_frame = tk.Frame(item_frame, bg='#4d7b5d')
            action_frame.pack(side=tk.RIGHT, padx=10, pady=5)

            total_label = tk.Label(action_frame, text=f"₹{item['price'] * item['quantity']:.2f}",
                                   font=('Arial', 10, 'bold'), fg='white', bg='#4d7b5d')
            total_label.pack()

            remove_btn = tk.Button(action_frame, text="🗑", font=('Arial', 12),
                                   bg='#d9534f', fg='white', width=3, height=1,
                                   command=lambda idx=i: self.remove_from_cart(idx))
            remove_btn.pack(pady=2)

        self.update_billing_summary()

    def remove_from_cart(self, index):
        if 0 <= index < len(self.cart_items):
            del self.cart_items[index]
            self.refresh_cart_display()

    def update_billing_summary(self):
        total_amount = sum(item["price"] * item["quantity"] for item in self.cart_items)
        discount_percent = 5  # Fixed 5% discount
        discount_amount = total_amount * (discount_percent / 100)
        net_amount = total_amount - discount_amount

        self.bill_amount_label.config(text=f"₹{total_amount:.2f}")
        self.discount_label.config(text=f"{discount_percent}%")
        self.net_pay_label.config(text=f"₹{net_amount:.2f}")

    def update_customer_info(self, event=None):
        name = self.customer_name_entry.get()
        contact = self.customer_contact_entry.get()
        bill_no = random.randint(20000000000, 29999999999)
        current_date = datetime.now().strftime("%d/%m/%Y")

        info_text = f"Customer Name: {name}\nPhone no: {contact}\nBill no: {bill_no}\nDate: {current_date}"
        self.customer_info_display.config(text=info_text)

    def print_bill(self):
        messagebox.showinfo("Print", "Bill sent to printer!")

    def clear_all_cart(self):
        self.cart_items.clear()
        self.refresh_cart_display()
        messagebox.showinfo("Success", "Cart cleared successfully!")

    def generate_bill(self):
        if not self.cart_items:
            messagebox.showerror("Error", "Cart is empty!")
            return

        # Customer details
        name = self.customer_name_entry.get()
        contact = self.customer_contact_entry.get()
        bill_no = random.randint(20000000000, 29999999999)
        current_date = datetime.now().strftime("%d/%m/%Y")
        current_datetime = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Generate bill content
        bill_content = "StockApp-Inventory\n"
        bill_content += "Phone No. 9905812734, Hyderabad, 210078\n"
        bill_content += "=" * 40 + "\n"
        bill_content += f"Customer Name: {name}\n"
        bill_content += f"Phone no: {contact}\n"
        bill_content += f"Bill no: {bill_no}\n"
        bill_content += f"Date: {current_date}\n"
        bill_content += "=" * 40 + "\n"
        bill_content += "ITEMS:\n"
        bill_content += "-" * 40 + "\n"

        total_amount = 0
        for item in self.cart_items:
            item_total = item["price"] * item["quantity"]
            total_amount += item_total
            bill_content += f"{item['name']:<20} {item['quantity']}x₹{item['price']:<8} ₹{item_total:.2f}\n"

        bill_content += "-" * 40 + "\n"
        bill_content += f"{'Total Amount:':<30} ₹{total_amount:.2f}\n"

        discount_amount = total_amount * 0.05
        net_amount = total_amount - discount_amount

        bill_content += f"{'Discount (5%):':<30} ₹{discount_amount:.2f}\n"
        bill_content += f"{'Net Amount:':<30} ₹{net_amount:.2f}\n"
        bill_content += "=" * 40 + "\n"
        bill_content += "Thank you for your business!\n"

        # Save bill to file
        try:
            # Create bills directory if it doesn't exist
            if not os.path.exists("bills"):
                os.makedirs("bills")

            # Generate filename with timestamp and customer name
            filename = f"bills/Bill_{current_datetime}_{name.replace(' ', '_')}.txt"

            with open(filename, 'w', encoding='utf-8') as file:
                file.write(bill_content)

            messagebox.showinfo("Success", f"Bill saved as {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save bill: {str(e)}")

        # Generate bill window (existing functionality)
        bill_window = tk.Toplevel(self.root)
        bill_window.title("Generated Bill")
        bill_window.geometry("400x600")
        bill_window.configure(bg='white')

        # Bill content display
        bill_text = scrolledtext.ScrolledText(bill_window, width=50, height=35,
                                              font=('Arial', 10), bg='white')
        bill_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        bill_text.insert(tk.END, bill_content)
        bill_text.config(state=tk.DISABLED)

    # Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = StockAppInventory(root)

        # Initialize cart with default items as shown in image
    app.cart_items = [
            {"name": "iPhone", "price": 23000, "quantity": 1},
            {"name": "Resistor", "price": 5, "quantity": 1}
        ]
    app.refresh_cart_display()

    root.mainloop()