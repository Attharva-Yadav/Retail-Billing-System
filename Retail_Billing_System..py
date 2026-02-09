import tkinter as tk
from tkinter import messagebox
import random
import os
import smtplib
from email.mime.text import MIMEText
import matplotlib.pyplot as plt
from datetime import datetime

# Persistent lists for today's sales (NO auto-plot initialization)
times = []
totals = []

# ============== ROOT WINDOW ==============
root = tk.Tk()
root.geometry("1450x850")
root.title("S.Y.MART")
root.config(bg="#1f3f46")   # Dark Teal (premium & calm)

# Fullscreen toggle
is_fullscreen = False
def toggle_fullscreen(event=None):
    global is_fullscreen
    is_fullscreen = not is_fullscreen
    root.attributes("-fullscreen", is_fullscreen)

def exit_fullscreen(event=None):
    global is_fullscreen
    is_fullscreen = False
    root.attributes("-fullscreen", False)

root.bind("<F11>", toggle_fullscreen)
root.bind("<Escape>", exit_fullscreen)

# ================= TITLE =================
title_frame = tk.Frame(root, bg="#1f1f1f")
title_frame.pack(fill="x")

tk.Label(
    title_frame, text="S.Y.MART",
    font=("Times New Roman", 32, "bold"),
    fg="gold", bg="#1f1f1f", pady=5
).pack()

# ================= CUSTOMER DETAILS =================
cust = tk.LabelFrame(root, text="Customer Details",
                     font=("Arial", 12, "bold"),
                     fg="gold", bg="#333333", bd=3)
cust.pack(fill="x", padx=10, pady=5)

cust_inner = tk.Frame(cust, bg="#333333")
cust_inner.pack(fill="x", padx=10, pady=8)

tk.Label(cust_inner, text="Name", fg="white", bg="#333333", font=("Arial", 11)).grid(row=0, column=0, padx=5, sticky="e")
name_entry = tk.Entry(cust_inner, width=20, font=("Arial", 11))
name_entry.grid(row=0, column=1, padx=5)

tk.Label(cust_inner, text="Phone", fg="white", bg="#333333", font=("Arial", 11)).grid(row=0, column=2, padx=5, sticky="e")
phone_entry = tk.Entry(cust_inner, width=15, font=("Arial", 11))
phone_entry.grid(row=0, column=3, padx=5)

tk.Label(cust_inner, text="Bill No", fg="white", bg="#333333", font=("Arial", 11)).grid(row=0, column=4, padx=5, sticky="e")
bill_entry = tk.Entry(cust_inner, width=10, font=("Arial", 11))
bill_entry.grid(row=0, column=5, padx=5)
bill_entry.insert(0, str(random.randint(1000, 9999)))

tk.Label(cust_inner, text="Email", fg="white", bg="#333333", font=("Arial", 11)).grid(row=0, column=6, padx=5, sticky="e")
email_entry = tk.Entry(cust_inner, width=20, font=("Arial", 11))
email_entry.grid(row=0, column=7, padx=5)

# Search button in customer section
tk.Button(cust_inner, text="Search", font=("Arial", 10, "bold"),
          bg="gold", fg="black", width=10, command=lambda: search_customer()).grid(row=0, column=8, padx=10)

# ================= MAIN CONTENT AREA =================
main_frame = tk.Frame(root, bg="#1f3f46")
main_frame.pack(fill="both", expand=True, padx=10, pady=5)

# ================= PRODUCT SECTIONS ==============
entries = {}

PRICES = {
    "Cosmetics": {"Bath Soap": 40, "Face Cream": 120, "Face Wash": 80, "Hair Spray": 180, "Hair Gel": 150, "Body Lotion": 200},
    "Grocery": {"Rice": 60, "Oil": 120, "Daal": 100, "Wheat": 50, "Sugar": 45, "Tea": 200},
    "Cold Drinks": {"Maaza": 60, "Pepsi": 55, "Sprite": 55, "Dew": 50, "Frooti": 45, "Coca Cola": 55}
}

TAX = {"Cosmetics": 0.05, "Grocery": 0.03, "Cold Drinks": 0.02}

def create_section(parent, title, items):
    f = tk.LabelFrame(parent, text=title,
                       font=("Arial", 14, "bold"),
                       fg="gold", bg="#3b3b3b", bd=3)
    f.pack(side="left", fill="both", expand=True, padx=3)
    
    for item in items:
        row_frame = tk.Frame(f, bg="#3b3b3b")
        row_frame.pack(fill="x", padx=10, pady=4)
        
        tk.Label(row_frame, text=f"{item} (₹{PRICES[title][item]})", 
                 font=("Arial", 11, "bold"), fg="white", bg="#3b3b3b").pack(side="left")
        
        e = tk.Entry(row_frame, width=5, font=("Arial", 11), justify="center")
        e.insert(0, "0")
        e.pack(side="right")
        entries[item] = e

# Products container
products_frame = tk.Frame(main_frame, bg="#1f3f46")
products_frame.pack(side="left", fill="both", expand=True)

create_section(products_frame, "Cosmetics", list(PRICES["Cosmetics"].keys()))
create_section(products_frame, "Grocery", list(PRICES["Grocery"].keys()))
create_section(products_frame, "Cold Drinks", list(PRICES["Cold Drinks"].keys()))

# Bill Area
bill_frame = tk.LabelFrame(main_frame, text="Bill Area",
                           font=("Arial", 14, "bold"),
                           fg="gold", bg="#1f1f1f", bd=3)
bill_frame.pack(side="right", fill="both", expand=True, padx=3)

bill_text = tk.Text(bill_frame, font=("Courier New", 10), bg="white", fg="black")
bill_text.pack(fill="both", expand=True, padx=5, pady=5)
bill_text.insert("end", "\n  ** Welcome Customer **\n")

# ================= BILL MENU =================
menu = tk.LabelFrame(root, text="Bill Menu",
                     font=("Arial", 12, "bold"),
                     fg="gold", bg="#333333", bd=3)
menu.pack(fill="x", padx=10, pady=5)

# Price/Tax row
price_frame = tk.Frame(menu, bg="#333333")
price_frame.pack(fill="x", padx=15, pady=5)

cosmetic_price_var = tk.StringVar(value="0")
grocery_price_var = tk.StringVar(value="0")
cold_price_var = tk.StringVar(value="0")

cosmetic_tax_var = tk.StringVar(value=str(int(TAX["Cosmetics"]*100))+"%")
grocery_tax_var = tk.StringVar(value=str(int(TAX["Grocery"]*100))+"%")
cold_tax_var = tk.StringVar(value=str(int(TAX["Cold Drinks"]*100))+"%")

# All price/tax labels in one row
col = 0
for label, price_var, tax_var in [
    ("Cosmetic", cosmetic_price_var, cosmetic_tax_var),
    ("Grocery", grocery_price_var, grocery_tax_var),
    ("Cold Drink", cold_price_var, cold_tax_var)
]:
    tk.Label(price_frame, text=f"{label}:", font=("Arial", 10), fg="white", bg="#333333").grid(row=0, column=col, padx=5)
    tk.Entry(price_frame, width=8, font=("Arial", 10), textvariable=price_var, state='readonly').grid(row=0, column=col+1, padx=2)
    tk.Label(price_frame, text="Tax:", font=("Arial", 10), fg="white", bg="#333333").grid(row=0, column=col+2, padx=5)
    tk.Entry(price_frame, width=5, font=("Arial", 10), textvariable=tax_var, state='readonly').grid(row=0, column=col+3, padx=2)
    col += 4

# ================= BUTTONS =================
btn_frame = tk.Frame(menu, bg="#333333")
btn_frame.pack(pady=10)

BILL_FILE = "bills.txt"

# ================= FUNCTIONS ==============
def total_bill():
    bill_text.delete("1.0", "end")
    bill_text.insert("end", f"Bill No: {bill_entry.get()}\n")
    bill_text.insert("end", f"Customer: {name_entry.get()}\n")
    bill_text.insert("end", f"Phone: {phone_entry.get()}\n")
    bill_text.insert("end", "-" * 30 + "\n")
    
    total_cosmetic = total_grocery = total_cold = 0
    for item, e in entries.items():
        try:
            qty = int(e.get())
        except:
            qty = 0
        if qty > 0:
            if item in PRICES["Cosmetics"]:
                price = PRICES["Cosmetics"][item]
                total_cosmetic += price * qty
            elif item in PRICES["Grocery"]:
                price = PRICES["Grocery"][item]
                total_grocery += price * qty
            elif item in PRICES["Cold Drinks"]:
                price = PRICES["Cold Drinks"][item]
                total_cold += price * qty
            bill_text.insert("end", f"{item:12} x{qty:<2} = ₹{price*qty}\n")
    
    tax_cosmetic = total_cosmetic * TAX["Cosmetics"]
    tax_grocery = total_grocery * TAX["Grocery"]
    tax_cold = total_cold * TAX["Cold Drinks"]
    
    cosmetic_price_var.set(f"{total_cosmetic:.2f}")
    grocery_price_var.set(f"{total_grocery:.2f}")
    cold_price_var.set(f"{total_cold:.2f}")
    
    total_amount = total_cosmetic + total_grocery + total_cold + tax_cosmetic + tax_grocery + tax_cold
    bill_text.insert("end", "-" * 30 + "\n")
    bill_text.insert("end", f"Tax: ₹{tax_cosmetic+tax_grocery+tax_cold:.2f}\n")
    bill_text.insert("end", f"TOTAL: ₹{total_amount:.2f}\n")
    
    with open(BILL_FILE, "a") as f:
        f.write(f"{bill_entry.get()}|{name_entry.get()}|{phone_entry.get()}|{email_entry.get()}|{total_amount:.2f}\n")
    messagebox.showinfo("Total", "Bill Calculated!")

def generate_bill():
    total_bill()
    messagebox.showinfo("Bill", "Bill Generated!")

def clear_bill():
    bill_text.delete("1.0", "end")
    bill_text.insert("end", "\n  ** Welcome Customer **\n")
    for e in entries.values():
        e.delete(0, "end")
        e.insert(0, "0")
    name_entry.delete(0, "end")
    phone_entry.delete(0, "end")
    email_entry.delete(0, "end")
    bill_entry.delete(0, "end")
    bill_entry.insert(0, str(random.randint(1000, 9999)))
    cosmetic_price_var.set("0")
    grocery_price_var.set("0")
    cold_price_var.set("0")

def print_bill():
    print(bill_text.get("1.0", "end"))
    messagebox.showinfo("Print", "Bill sent to printer!")

def search_customer():
    bill_no = bill_entry.get()
    if os.path.exists(BILL_FILE):
        with open(BILL_FILE, "r") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) == 5:
                    bn, name, phone, email, total = parts
                    if bn == bill_no:
                        name_entry.delete(0, "end")
                        name_entry.insert(0, name)
                        phone_entry.delete(0, "end")
                        phone_entry.insert(0, phone)
                        email_entry.delete(0, "end")
                        email_entry.insert(0, email)
                        messagebox.showinfo("Found", f"Customer: {name}\nTotal: ₹{total}")
                        return
        messagebox.showwarning("Search", "Bill not found!")
    else:
        messagebox.showwarning("Search", "No bills found!")

def email_bill():
    sender_email = "atharvay1116@gmail.com"
    sender_password = "lnaa oipa xwwh znmf"
    recipient_email = email_entry.get().strip()
    if not recipient_email:
        messagebox.showwarning("Email", "Please enter customer email!")
        return
    bill_content = bill_text.get("1.0", "end")
    msg = MIMEText(bill_content)
    msg["Subject"] = f"Your Bill #{bill_entry.get()}"
    msg["From"] = sender_email
    msg["To"] = recipient_email
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        messagebox.showinfo("Email", f"Bill sent to {recipient_email}!")
    except Exception as e:
        messagebox.showerror("Email", f"Failed:\n{e}")

# ============= SALES GRAPH FUNCTIONS =============
def sales_graphs_window():
    sales = {}
    category_sales = {"Cosmetics": 0, "Grocery": 0, "Cold Drinks": 0}

    for item, e in entries.items():
        try:
            qty = int(e.get())
        except:
            qty = 0
        if qty > 0:
            sales[item] = qty
            if item in PRICES["Cosmetics"]:
                category_sales["Cosmetics"] += qty
            elif item in PRICES["Grocery"]:
                category_sales["Grocery"] += qty
            else:
                category_sales["Cold Drinks"] += qty

    if not sales:
        messagebox.showwarning("Sales Analysis", "No sales data!")
        return

    win = tk.Toplevel(root)
    win.title("Sales Analysis")
    win.geometry("350x250")
    win.config(bg="#333333")

    tk.Label(win, text="Sales Reports", font=("Arial", 14, "bold"), fg="gold", bg="#333333").pack(pady=10)

    tk.Button(win, text="Bar Chart", width=20, bg="lightgreen", font=("Arial", 11, "bold"),
              command=lambda: bar_category(category_sales)).pack(pady=5)
    tk.Button(win, text="Pie Chart", width=20, bg="skyblue", font=("Arial", 11, "bold"),
              command=lambda: pie_products(sales)).pack(pady=5)
    tk.Button(win, text="Line Chart", width=20, bg="orange", font=("Arial", 11, "bold"),
              command=line_sales).pack(pady=5)

def bar_category(category_sales):
    plt.figure(figsize=(8, 5))
    plt.bar(category_sales.keys(), category_sales.values(), color=['#ff6b6b', '#4ecdc4', '#ffe66d'])
    plt.title("Category Wise Sales")
    plt.xlabel("Category")
    plt.ylabel("Quantity")
    plt.tight_layout()
    plt.show()

def pie_products(sales):
    plt.figure(figsize=(8, 6))
    plt.pie(sales.values(), labels=sales.keys(), autopct='%1.1f%%')
    plt.title("Product Distribution")
    plt.tight_layout()
    plt.show()

def line_sales():
    now = datetime.now().strftime("%H:%M:%S")
    total = sum(int(e.get()) if e.get().isdigit() else 0 for e in entries.values())
    if totals:
        total += totals[-1]
    times.append(now)
    totals.append(total)

    plt.figure(figsize=(8, 5))
    plt.plot(times, totals, marker='o', linestyle='-', color='#6366f1', linewidth=2)
    plt.title("Sales Over Time")
    plt.xlabel("Time")
    plt.ylabel("Items Sold")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

# ================= CREATE BUTTONS =================
buttons = [
    ("Total", "lightgreen", total_bill),
    ("Generate Bill", "skyblue", generate_bill),
    ("Email", "orange", email_bill),
    ("Print", "violet", print_bill),
    ("Clear", "red", clear_bill),
    ("Sales Analysis", "gold", sales_graphs_window),
]

for i, (text, color, cmd) in enumerate(buttons):
    tk.Button(btn_frame, text=text, bg=color, font=("Arial", 11, "bold"), 
              width=12, command=cmd).grid(row=0, column=i, padx=5, pady=5)

root.mainloop()