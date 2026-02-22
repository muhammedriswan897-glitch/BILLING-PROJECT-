# ---------------- IMPORTS ----------------
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import mysql.connector
import datetime
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

# ---------------- DATABASE CONNECTION ----------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="riswan1234",
    database="pos_system"
)
cursor = db.cursor()

# ---------------- MAIN WINDOW ----------------
root = tk.Tk()
root.title("ZARA Billing")
root.geometry("1400x800")
root.configure(bg="#f0f2f5")

# ---------------- COLORS ----------------
SIDEBAR_BG = "#1e272e"
BUTTON_BG = "#485460"
CONTENT_BG = "#f0f2f5"
ACCENT_COLOR = "#ff6b81"

# ---------------- LOAD ICONS ----------------
try:
    icon_dashboard = ImageTk.PhotoImage(Image.open("icons/dashboard.png").resize((24,24)))
    icon_products = ImageTk.PhotoImage(Image.open("icons/products.png").resize((24,24)))
    icon_sell = ImageTk.PhotoImage(Image.open("icons/sell.png").resize((24,24)))
    icon_reports = ImageTk.PhotoImage(Image.open("icons/reports.png").resize((24,24)))
    icon_exit = ImageTk.PhotoImage(Image.open("icons/exit.png").resize((24,24)))
    icon_total = ImageTk.PhotoImage(Image.open("icons/total.png").resize((32,32)))
    icon_stock = ImageTk.PhotoImage(Image.open("icons/stock.png").resize((32,32)))
    icon_sales = ImageTk.PhotoImage(Image.open("icons/sales.png").resize((32,32)))
    icon_low = ImageTk.PhotoImage(Image.open("icons/low.png").resize((32,32)))
    icon_profit = ImageTk.PhotoImage(Image.open("icons/profit.png").resize((32,32)))
    logo_img = ImageTk.PhotoImage(Image.open("icons/logo.png").resize((100,100)))
except:
    icon_dashboard = icon_products = icon_sell = icon_reports = icon_exit = None
    icon_total = icon_stock = icon_sales = icon_low = icon_profit = logo_img = None

# ---------------- FRAMES ----------------
sidebar = tk.Frame(root, bg=SIDEBAR_BG, width=240)
sidebar.pack(side=tk.LEFT, fill=tk.Y)

content_frame = tk.Frame(root, bg=CONTENT_BG)
content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

if logo_img:
    tk.Label(sidebar, image=logo_img, bg=SIDEBAR_BG).pack(pady=20)

tk.Label(sidebar, text="ZARA ERP", bg=SIDEBAR_BG, fg="white", font=("Arial", 18, "bold")).pack(pady=10)

menu_items = [
    ("Dashboard", icon_dashboard),
    ("Products", icon_products),
    ("Sell", icon_sell),
    ("Reports", icon_reports)
]

# ---------------- HELPER FUNCTION ----------------
def clear_content():
    for widget in content_frame.winfo_children():
        widget.destroy()

# ---------------- DASHBOARD ----------------
def open_dashboard():
    clear_content()

    # Logo at top
    if logo_img:
        tk.Label(content_frame, image=logo_img, bg=CONTENT_BG).pack(pady=10)

    tk.Label(content_frame, text="📊 Dashboard", font=("Arial", 24, "bold"), bg=CONTENT_BG).pack(pady=10)

    # Stats
    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(stock) FROM products")
    total_stock = cursor.fetchone()[0] or 0

    today = datetime.date.today()
    cursor.execute("SELECT SUM(total_amount) FROM sales WHERE DATE(sale_date)=%s", (today,))
    today_sales = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(total_profit) FROM sales WHERE DATE(sale_date)=%s", (today,))
    today_profit = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM products WHERE stock<5")
    low_stock = cursor.fetchone()[0]

    stats = [
        ("Total Products", total_products, ACCENT_COLOR, icon_total),
        ("Total Stock", total_stock, "#ffa502", icon_stock),
        ("Today Sales ₹", today_sales, "#ffca28", icon_sales),
        ("Today Profit ₹", today_profit, "#2ed573", icon_profit),
        ("Low Stock Items", low_stock, "#ff4757", icon_low)
    ]

    card_frame = tk.Frame(content_frame, bg=CONTENT_BG)
    card_frame.pack(pady=10, fill=tk.X)

    for title, value, color, icon in stats:
        frame = tk.Frame(card_frame, bg=color, width=250, height=120)
        frame.pack(side=tk.LEFT, padx=10)
        frame.pack_propagate(False)

        inner_frame = tk.Frame(frame, bg=color)
        inner_frame.place(relx=0.5, rely=0.5, anchor='center')

        if icon:
            tk.Label(inner_frame, image=icon, bg=color).pack(pady=5)
        tk.Label(inner_frame, text=title, bg=color, fg="white", font=("Arial", 12, "bold")).pack()
        tk.Label(inner_frame, text=value, font=("Arial", 16, "bold"), fg="white", bg=color).pack()

    # Pie Chart
    cursor.execute("SELECT SUM(total_profit), SUM(total_amount - total_profit), SUM(total_amount) FROM sales")
    result = cursor.fetchone()
    if result:
        profit_total, loss_total, revenue_total = result

        labels_all = ['Profit', 'Loss', 'Revenue']
        values_all = [profit_total, loss_total, revenue_total]
        colors_all = ['#2ed573', '#ff4757', '#ffca28']

        labels = [l for l, v in zip(labels_all, values_all) if v > 0]
        values = [v for v in values_all if v > 0]
        colors = [c for c, v in zip(colors_all, values_all) if v > 0]

        if values:
            fig, ax = plt.subplots(figsize=(6,6))
            ax.pie(values, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
            ax.set_title("Sales Overview", fontsize=14, fontweight="bold")
            canvas = FigureCanvasTkAgg(fig, master=content_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(pady=20)

# ---------------- PRODUCTS ----------------
def open_products():
    clear_content()
    tk.Label(content_frame, text="📦 Products", font=("Arial", 22, "bold"), bg=CONTENT_BG).pack(pady=20)

    form = tk.Frame(content_frame, bg=CONTENT_BG)
    form.pack()

    tk.Label(form, text="Code:", bg=CONTENT_BG).grid(row=0, column=0)
    code = tk.Entry(form)
    code.grid(row=0, column=1)

    tk.Label(form, text="Name:", bg=CONTENT_BG).grid(row=0, column=2)
    name = tk.Entry(form)
    name.grid(row=0, column=3)

    tk.Label(form, text="Price:", bg=CONTENT_BG).grid(row=1, column=0)
    price = tk.Entry(form)
    price.grid(row=1, column=1)

    tk.Label(form, text="Stock:", bg=CONTENT_BG).grid(row=1, column=2)
    stock = tk.Entry(form)
    stock.grid(row=1, column=3)

    def save():
        cursor.execute(
            "INSERT INTO products (product_code,name,price,stock) VALUES (%s,%s,%s,%s)",
            (code.get(), name.get(), price.get(), stock.get())
        )
        db.commit()
        messagebox.showinfo("Success", "Product Added")
        open_products()

    tk.Button(form, text="Save", bg=ACCENT_COLOR, fg="white", command=save).grid(row=2, column=3, pady=10)

    tree = ttk.Treeview(content_frame, columns=("ID","Code","Name","Price","Stock"), show="headings")
    for col in ("ID","Code","Name","Price","Stock"):
        tree.heading(col, text=col)
    tree.pack(fill=tk.BOTH, expand=True, pady=20)

    cursor.execute("SELECT * FROM products")
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)

# ---------------- BILLING ----------------
def open_billing():
    clear_content()
    tk.Label(content_frame, text="🧾 Billing", font=("Arial", 22, "bold"), bg=CONTENT_BG).pack(pady=20)
    tk.Label(content_frame, text="Customer Name:", bg=CONTENT_BG).pack()
    cname = tk.Entry(content_frame)
    cname.pack()
    tk.Label(content_frame, text="Product Code:", bg=CONTENT_BG).pack()
    pcode = tk.Entry(content_frame)
    pcode.pack()
    tk.Label(content_frame, text="Quantity:", bg=CONTENT_BG).pack()
    qty = tk.Entry(content_frame)
    qty.pack()

    def generate():
        cursor.execute("SELECT price, stock, profit FROM products WHERE product_code=%s", (pcode.get(),))
        result = cursor.fetchone()
        if not result:
            messagebox.showerror("Error", "Product not found")
            return

        price, stock, profit_per_item = result
        quantity = int(qty.get())
        if quantity > stock:
            messagebox.showerror("Error", "Not enough stock")
            return

        total = price * quantity
        total_profit = profit_per_item * quantity

        cursor.execute("UPDATE products SET stock=stock-%s WHERE product_code=%s", (quantity, pcode.get()))
        cursor.execute(
            "INSERT INTO sales (customer_name,total_amount,total_profit,sale_date) VALUES (%s,%s,%s,NOW())",
            (cname.get(), total, total_profit)
        )
        db.commit()
        messagebox.showinfo("Invoice", f"Total Amount: ₹{total}")
        open_dashboard()

    tk.Button(content_frame, text="Generate Invoice", bg=ACCENT_COLOR, fg="white", command=generate).pack(pady=20)

# ---------------- LOW STOCK ----------------
def open_low_stock():
    clear_content()
    tk.Label(content_frame, text="⚠ Low Stock", font=("Arial", 22, "bold"), bg=CONTENT_BG, fg="red").pack(pady=20)
    cursor.execute("SELECT name, stock FROM products WHERE stock < 5")
    data = cursor.fetchall()
    if not data:
        tk.Label(content_frame, text="No Low Stock Items", bg=CONTENT_BG).pack()
    else:
        for item in data:
            tk.Label(content_frame, text=f"{item[0]} - {item[1]} left", bg=CONTENT_BG).pack()

# ---------------- MENU ACTION ----------------
def menu_action(name):
    if name == "Dashboard":
        open_dashboard()
    elif name == "Products":
        open_products()
    elif name == "Sell":
        open_billing()
    elif name == "Reports":
        open_low_stock()

# ---------------- SIDEBAR BUTTONS ----------------
for name, icon in menu_items:
    tk.Button(
        sidebar, text=f"  {name}", image=icon, compound="left",
        bg=BUTTON_BG, fg="white", relief="flat", anchor="w",
        pady=10, padx=10, command=lambda i=name: menu_action(i)
    ).pack(fill=tk.X, pady=2)

tk.Button(
    sidebar, text="  Exit", image=icon_exit, compound="left",
    bg="#ff4757", fg="white", pady=10, command=root.destroy
).pack(side=tk.BOTTOM, fill=tk.X)

# ---------------- RUN DASHBOARD ----------------
open_dashboard()
root.mainloop()
