import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime, date

DATA_FILE = 'data.json'
STAFF_FILE = 'company_staff.json'

LATE_FEE_PER_DAY = 500


def load_data():
    default_main = {"clients": [], "cars": [], "rentals": []}
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                loaded_main = json.load(f)
            for key in default_main:
                if key not in loaded_main:
                    loaded_main[key] = default_main[key]
        except json.JSONDecodeError:
            loaded_main = default_main
    else:
        loaded_main = default_main

    if os.path.exists(STAFF_FILE):
        try:
            with open(STAFF_FILE, 'r') as f:
                staff_data = json.load(f)
        except json.JSONDecodeError:
            staff_data = []
    else:
        staff_data = [{"id": 1, "password": "admin123"}]
        save_staff(staff_data)

    loaded_main["company_staff"] = staff_data
    return loaded_main


def save_data(data):
    save_dict = {k: data[k] for k in ["clients", "cars", "rentals"]}
    with open(DATA_FILE, 'w') as f:
        json.dump(save_dict, f, indent=4)


def save_staff(staff_list):
    with open(STAFF_FILE, 'w') as f:
        json.dump(staff_list, f, indent=4)


class CarRentalApp:
    def __init__(self, root, role):
        self.root = root
        self.root.title("Car Rental System")
        self.role = role
        self.data = load_data()

        self.logout_btn = ttk.Button(self.root, text="Logout", command=self.logout)
        self.logout_btn.pack(anchor="ne", padx=10, pady=5)

        self.tab_control = ttk.Notebook(root)
        self.car_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.car_tab, text="Cars")

        if self.role == "client":
            self.rental_tab = ttk.Frame(self.tab_control)
            self.tab_control.add(self.rental_tab, text="Rentals")

        if self.role == "company":
            self.clients_tab = ttk.Frame(self.tab_control)
            self.tab_control.add(self.clients_tab, text="Clients")
            self.revenue_tab = ttk.Frame(self.tab_control)
            self.tab_control.add(self.revenue_tab, text="Revenue")

        self.tab_control.pack(expand=1, fill="both")
        self.tab_control.bind("<<NotebookTabChanged>>", self.refresh_tabs)

        self.setup_car_tab()
        if self.role == "client":
            self.setup_rental_tab()
        if self.role == "company":
            self.setup_clients_tab()
            self.setup_revenue_tab()

        self.refresh_tabs()

    def logout(self):
        self.root.destroy()
        login_root = tk.Tk()
        LoginWindow(login_root)
        login_root.mainloop()

    def refresh_tabs(self, event=None):
        self.data = load_data()
        self.update_car_list()
        if self.role == "company":
            self.update_clients_list()
            self.update_revenue()
        if self.role == "client":
            self.update_rental_list()
            self.update_combo_boxes()

    # ── Cars Tab ───────────────────────────────────────────────────────────────
    def setup_car_tab(self):
        search_frame = ttk.Frame(self.car_tab)
        search_frame.pack(pady=10, fill="x", padx=10)

        ttk.Label(search_frame, text="Search by Model/Year:").grid(row=0, column=0, padx=5)
        self.search_entry = ttk.Entry(search_frame)
        self.search_entry.grid(row=0, column=1, padx=5)
        ttk.Button(search_frame, text="Search", command=self.search_cars).grid(row=0, column=2, padx=5)
        ttk.Button(search_frame, text="Clear", command=self.clear_search).grid(row=0, column=3, padx=5)

        self.car_listbox = tk.Listbox(self.car_tab, height=15, width=80)
        self.car_listbox.pack(pady=10, padx=10, fill="both", expand=True)

        if self.role == "company":
            frame = ttk.Frame(self.car_tab)
            frame.pack(pady=10)

            ttk.Label(frame, text="Model:").grid(row=0, column=0, padx=5, pady=5)
            self.car_model_entry = ttk.Entry(frame)
            self.car_model_entry.grid(row=0, column=1, padx=5, pady=5)

            ttk.Label(frame, text="Year:").grid(row=1, column=0, padx=5, pady=5)
            self.car_year_entry = ttk.Entry(frame)
            self.car_year_entry.grid(row=1, column=1, padx=5, pady=5)

            ttk.Label(frame, text="Daily Rate (₹):").grid(row=2, column=0, padx=5, pady=5)
            self.car_rate_entry = ttk.Entry(frame)
            self.car_rate_entry.grid(row=2, column=1, padx=5, pady=5)

            ttk.Button(frame, text="Add Car", command=self.add_car).grid(row=3, column=0, columnspan=2, pady=10)
            ttk.Button(frame, text="Delete Selected Car", command=self.delete_car).grid(row=4, column=0, columnspan=2, pady=5)

        self.update_car_list()

    def update_car_list(self, cars=None):
        self.car_listbox.delete(0, tk.END)
        if cars is None:
            cars = self.data["cars"]
        for car in cars:
            status = "Available" if car["available"] else "Rented"
            self.car_listbox.insert(tk.END,
                                    f"ID: {car['id']} | {car['model']} ({car['year']}) | ₹{car['daily_rate']}/day | {status}")

    def search_cars(self):
        query = self.search_entry.get().strip().lower()
        if not query:
            self.update_car_list()
            return
        filtered = [car for car in self.data["cars"]
                    if query in car["model"].lower() or query in str(car["year"])]
        self.update_car_list(filtered)

    def clear_search(self):
        self.search_entry.delete(0, tk.END)
        self.update_car_list()

    def add_car(self):
        model = self.car_model_entry.get().strip()
        year_str = self.car_year_entry.get().strip()
        rate_str = self.car_rate_entry.get().strip()

        if not all([model, year_str, rate_str]):
            messagebox.showerror("Error", "All fields are required!")
            return

        try:
            year = int(year_str)
            rate = float(rate_str)
        except ValueError:
            messagebox.showerror("Error", "Year must be integer, rate must be a number!")
            return

        new_id = max([c["id"] for c in self.data["cars"]] + [0]) + 1
        self.data["cars"].append({"id": new_id, "model": model, "year": year, "daily_rate": rate, "available": True})
        save_data(self.data)
        self.refresh_tabs()

        # Clear input fields after successful addition
        self.car_model_entry.delete(0, tk.END)
        self.car_year_entry.delete(0, tk.END)
        self.car_rate_entry.delete(0, tk.END)

        messagebox.showinfo("Success", "Car added successfully!")

    def delete_car(self):
        selected = self.car_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "Select a car!")
            return
        index = selected[0]
        car_id = self.data["cars"][index]["id"]

        if any(r["car_id"] == car_id and not r.get("returned", False) for r in self.data["rentals"]):
            messagebox.showerror("Error", "Cannot delete rented car!")
            return

        del self.data["cars"][index]
        save_data(self.data)
        self.refresh_tabs()
        messagebox.showinfo("Success", "Car deleted!")

    # ── Clients Tab (Company only) ─────────────────────────────────────────────
    def setup_clients_tab(self):
        self.clients_listbox = tk.Listbox(self.clients_tab, height=20, width=90)
        self.clients_listbox.pack(pady=20, padx=20, fill="both", expand=True)
        ttk.Label(self.clients_tab, text="Registered Clients (View Only)", font=("Helvetica", 12)).pack(pady=10)
        self.update_clients_list()

    def update_clients_list(self):
        self.clients_listbox.delete(0, tk.END)
        if not self.data["clients"]:
            self.clients_listbox.insert(tk.END, "No clients registered yet.")
        else:
            for client in self.data["clients"]:
                self.clients_listbox.insert(tk.END,
                    f"ID: {client['id']} | Name: {client['name']} | Email: {client['email']} | Phone: {client['phone']}")

    # ── Rentals Tab (Client only) ──────────────────────────────────────────────
    def setup_rental_tab(self):
        filter_frame = ttk.Frame(self.rental_tab)
        filter_frame.pack(pady=10)

        ttk.Label(filter_frame, text="Show:").grid(row=0, column=0, padx=5)
        self.rental_filter_var = tk.StringVar(value="All")
        ttk.Radiobutton(filter_frame, text="All", variable=self.rental_filter_var, value="All", command=self.update_rental_list).grid(row=0, column=1)
        ttk.Radiobutton(filter_frame, text="Active", variable=self.rental_filter_var, value="Active", command=self.update_rental_list).grid(row=0, column=2)
        ttk.Radiobutton(filter_frame, text="Returned", variable=self.rental_filter_var, value="Returned", command=self.update_rental_list).grid(row=0, column=3)

        self.rental_listbox = tk.Listbox(self.rental_tab, height=15, width=100)
        self.rental_listbox.pack(pady=10, padx=10, fill="both", expand=True)

        ctrl_frame = ttk.Frame(self.rental_tab)
        ctrl_frame.pack(pady=10)

        ttk.Label(ctrl_frame, text="Select Client:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.client_var = tk.StringVar()
        self.client_combo = ttk.Combobox(ctrl_frame, textvariable=self.client_var, state="readonly")
        self.client_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(ctrl_frame, text="Select Car:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.car_var = tk.StringVar()
        self.car_combo = ttk.Combobox(ctrl_frame, textvariable=self.car_var, state="readonly")
        self.car_combo.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(ctrl_frame, text="Start Date (YYYY-MM-DD):").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.start_date_entry = ttk.Entry(ctrl_frame)
        self.start_date_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(ctrl_frame, text="End Date (YYYY-MM-DD):").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.end_date_entry = ttk.Entry(ctrl_frame)
        self.end_date_entry.grid(row=3, column=1, padx=5, pady=5)

        ttk.Button(ctrl_frame, text="Rent Car", command=self.rent_car).grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(ctrl_frame, text="Return Selected Rental", command=self.return_car).grid(row=5, column=0, columnspan=2, pady=5)

        self.update_combo_boxes()
        self.update_rental_list()

    def update_combo_boxes(self):
        client_names = [c["name"] for c in self.data["clients"]]
        self.client_combo['values'] = client_names
        if client_names:
            self.client_combo.current(0)

        available_cars = [c for c in self.data["cars"] if c["available"]]
        car_display = [f"{c['model']} ({c['year']}) - ₹{c['daily_rate']}/day" for c in available_cars]
        self.car_combo['values'] = car_display
        if car_display:
            self.car_combo.current(0)

        self.available_car_ids = [c["id"] for c in available_cars]

    def update_rental_list(self):
        self.rental_listbox.delete(0, tk.END)
        filter_type = self.rental_filter_var.get()

        for rental in self.data["rentals"]:
            if filter_type == "Active" and rental.get("returned", False):
                continue
            if filter_type == "Returned" and not rental.get("returned", False):
                continue

            client = next((c for c in self.data["clients"] if c["id"] == rental["client_id"]), {"name": "Unknown"})
            car = next((c for c in self.data["cars"] if c["id"] == rental["car_id"]), {"model": "Unknown"})
            status = "Returned" if rental.get("returned", False) else "Active"
            self.rental_listbox.insert(tk.END,
                                       f"ID: {rental['id']} | Client: {client['name']} | Car: {car['model']} | "
                                       f"{rental['start_date']} → {rental['end_date']} | ₹{rental['total_cost']} | {status}")

    def rent_car(self):
        client_name = self.client_var.get()
        car_display = self.car_var.get()
        start_date = self.start_date_entry.get().strip()
        end_date = self.end_date_entry.get().strip()

        if not all([client_name, car_display, start_date, end_date]):
            messagebox.showerror("Error", "All fields required!")
            return

        client = next((c for c in self.data["clients"] if c["name"] == client_name), None)
        if not client:
            messagebox.showerror("Error", "Invalid client!")
            return
        client_id = client["id"]

        try:
            idx = self.car_combo['values'].index(car_display)
            car_id = self.available_car_ids[idx]
        except ValueError:
            messagebox.showerror("Error", "Invalid car selection!")
            return

        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD.")
            return

        if end <= start:
            messagebox.showerror("Error", "End date must be after start date!")
            return

        car = next((c for c in self.data["cars"] if c["id"] == car_id), None)
        if not car or not car["available"]:
            messagebox.showerror("Error", "Car not available!")
            return

        days = (end - start).days
        total_cost = days * car["daily_rate"]

        new_id = max([r["id"] for r in self.data["rentals"]] + [0]) + 1
        self.data["rentals"].append({
            "id": new_id,
            "client_id": client_id,
            "car_id": car_id,
            "start_date": start_date,
            "end_date": end_date,
            "total_cost": total_cost,
            "returned": False
        })

        car["available"] = False
        save_data(self.data)
        self.refresh_tabs()
        messagebox.showinfo("Success", f"Car rented successfully!\nTotal cost: ₹{total_cost}")

    def return_car(self):
        selected = self.rental_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "Select a rental to return!")
            return
        index = selected[0]
        rental = self.data["rentals"][index]

        if rental.get("returned", False):
            messagebox.showerror("Error", "Already returned!")
            return

        today = date.today()
        end_date = datetime.strptime(rental["end_date"], "%Y-%m-%d").date()
        days_late = (today - end_date).days
        late_fee = max(0, days_late) * LATE_FEE_PER_DAY

        rental["returned"] = True
        rental["return_date"] = today.strftime("%Y-%m-%d")
        rental["late_fee"] = late_fee

        car = next((c for c in self.data["cars"] if c["id"] == rental["car_id"]), None)
        if car:
            car["available"] = True

        save_data(self.data)
        self.refresh_tabs()

        msg = "Car returned successfully!"
        if late_fee > 0:
            msg += f"\nLate by {days_late} day(s) → Penalty: ₹{late_fee}"
        messagebox.showinfo("Success", msg)

    # ── Revenue Tab (Company only) ─────────────────────────────────────────────
    def setup_revenue_tab(self):
        self.revenue_label = ttk.Label(self.revenue_tab, text="Total Revenue: Calculating...", font=("Helvetica", 14))
        self.revenue_label.pack(pady=50)
        self.update_revenue()

    def update_revenue(self):
        total = sum(r["total_cost"] for r in self.data["rentals"])
        self.revenue_label.config(text=f"Total Revenue: ₹{total:.2f}")


class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Login - Car Rental System")
        self.root.geometry("400x500")

        ttk.Label(root, text="Select Role:", font=("Helvetica", 12)).pack(pady=15)

        self.role_var = tk.StringVar(value="client")
        ttk.Radiobutton(root, text="Client", variable=self.role_var, value="client", command=self.update_fields).pack()
        ttk.Radiobutton(root, text="Company Staff", variable=self.role_var, value="company", command=self.update_fields).pack(pady=10)

        self.client_frame = ttk.LabelFrame(root, text="Client Login / Register")
        ttk.Label(self.client_frame, text="Name:").pack(pady=5)
        self.name_entry = ttk.Entry(self.client_frame, width=30)
        self.name_entry.pack(pady=5)

        ttk.Label(self.client_frame, text="Email:").pack(pady=5)
        self.email_entry = ttk.Entry(self.client_frame, width=30)
        self.email_entry.pack(pady=5)

        ttk.Label(self.client_frame, text="Phone (digits only):").pack(pady=5)
        self.phone_entry = ttk.Entry(self.client_frame, width=30)
        self.phone_entry.pack(pady=5)

        ttk.Label(self.client_frame, text="Password:").pack(pady=5)
        self.password_entry = ttk.Entry(self.client_frame, width=30, show="*")
        self.password_entry.pack(pady=5)

        self.company_frame = ttk.LabelFrame(root, text="Company Staff Login")
        ttk.Label(self.company_frame, text="Staff ID (exactly 10 digits):").pack(pady=5)
        self.id_entry = ttk.Entry(self.company_frame, width=30)
        self.id_entry.pack(pady=5)

        ttk.Label(self.company_frame, text="Password:").pack(pady=5)
        self.company_password_entry = ttk.Entry(self.company_frame, width=30, show="*")
        self.company_password_entry.pack(pady=5)

        self.register_button = ttk.Button(self.company_frame, text="Register New Staff", command=self.register_staff)

        btn_frame = ttk.Frame(root)
        btn_frame.pack(pady=20)

        ttk.Button(btn_frame, text="Login", command=self.login, width=15).grid(row=0, column=0, padx=10)
        ttk.Button(btn_frame, text="Exit", command=root.quit, width=15).grid(row=0, column=1, padx=10)

        self.update_fields()

    def update_fields(self):
        role = self.role_var.get()
        if role == "client":
            self.company_frame.pack_forget()
            self.register_button.pack_forget()
            self.client_frame.pack(pady=10, padx=20, fill="x")
        else:
            self.client_frame.pack_forget()
            self.company_frame.pack(pady=10, padx=20, fill="x")
            self.register_button.pack(pady=10)

    def register_staff(self):
        new_id_str = self.id_entry.get().strip()
        password = self.company_password_entry.get()

        if not new_id_str or not password:
            messagebox.showerror("Error", "Staff ID and password required!")
            return

        if not (new_id_str.isdigit() and len(new_id_str) == 10):
            messagebox.showerror("Error", "Staff ID must be exactly 10 digits!")
            return

        new_id = int(new_id_str)

        confirm = simpledialog.askstring("Confirm Password", "Re-enter password:", show="*")
        if confirm is None or password != confirm:
            messagebox.showerror("Error", "Passwords do not match!")
            return

        data = load_data()
        staff_list = data["company_staff"]

        if any(s["id"] == new_id for s in staff_list):
            messagebox.showerror("Error", "Staff ID already exists!")
            return

        staff_list.append({"id": new_id, "password": password})
        save_staff(staff_list)
        messagebox.showinfo("Success", f"Staff registered!\nID: {new_id}")

        self.id_entry.delete(0, tk.END)
        self.company_password_entry.delete(0, tk.END)

    def login(self):
        role = self.role_var.get()
        data = load_data()

        if role == "client":
            name = self.name_entry.get().strip()
            email = self.email_entry.get().strip()
            phone = self.phone_entry.get().strip()
            password = self.password_entry.get()

            if not all([name, email, phone, password]):
                messagebox.showerror("Error", "All fields required!")
                return

            if not phone.isdigit():
                messagebox.showerror("Error", "Phone number must contain only digits!")
                return

            existing = next((c for c in data["clients"] if c["email"] == email), None)
            if existing:
                if existing["password"] != password:
                    messagebox.showerror("Error", "Incorrect password!")
                    return
                messagebox.showinfo("Welcome", f"Welcome back, {existing['name']}!")
            else:
                new_id = max([c["id"] for c in data["clients"]] + [0]) + 1
                data["clients"].append({
                    "id": new_id,
                    "name": name,
                    "email": email,
                    "phone": phone,
                    "password": password
                })
                save_data(data)
                messagebox.showinfo("Success", "Registered successfully!")

        else:  # company
            staff_id_str = self.id_entry.get().strip()
            password = self.company_password_entry.get()

            if not staff_id_str or not password:
                messagebox.showerror("Error", "Staff ID and password required!")
                return

            if not (staff_id_str.isdigit() and len(staff_id_str) == 10):
                messagebox.showerror("Error", "Staff ID must be exactly 10 digits!")
                return

            try:
                staff_id = int(staff_id_str)
            except ValueError:
                messagebox.showerror("Error", "Invalid Staff ID!")
                return

            staff = next((s for s in data["company_staff"] if s["id"] == staff_id), None)
            if not staff or staff["password"] != password:
                messagebox.showerror("Error", "Invalid credentials!")
                return

            messagebox.showinfo("Welcome", f"Welcome, Staff (ID: {staff_id})!")

        self.root.destroy()
        main_root = tk.Tk()
        app = CarRentalApp(main_root, role)
        main_root.mainloop()


if __name__ == "__main__":
    login_root = tk.Tk()
    LoginWindow(login_root)
    login_root.mainloop()