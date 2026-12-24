import csv
import os
from datetime import date

# --- Shared File Paths & Schemas ---
DATA_DIR = "data"
FARMERS_FILE = os.path.join(DATA_DIR, "farmers.csv")
OWNERS_FILE = os.path.join(DATA_DIR, "owners.csv")
EQUIPMENT_FILE = os.path.join(DATA_DIR, "equipment.csv")
MAINTENANCE_FILE = os.path.join(DATA_DIR, "maintenance.csv")

SCHEMAS = {
    FARMERS_FILE: ["farmer_id", "name", "contact", "address"],
    OWNERS_FILE: ["owner_id", "name", "contact", "address"],
    EQUIPMENT_FILE: [
        "equipment_id",
        "name",
        "category",
        "owner_name",
        "owner_contact",
        "daily_rate",
        "availability",
        "condition",
    ],
    MAINTENANCE_FILE: [
        "maintenance_id",
        "equipment_id",
        "date",
        "description",
        "cost",
        "status",
    ],
}

EQUIPMENT_TYPES = ["Tractor", "Harvester", "Seed Drill", "Irrigation Pump"]
AVAILABILITY_STATES = ["Available", "Rented", "Maintenance"]
CONDITION_STATES = ["Good", "Fair", "Needs Maintenance"]
MAINTENANCE_STATUSES = ["Pending", "Completed"]


# --- Core CSV Utilities ---
def init_storage():
    """Create data directory and CSV files with headers if they don't exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    for filepath, headers in SCHEMAS.items():
        if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
            with open(filepath, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(headers)


def load_records(filepath):
    init_storage()
    with open(filepath, mode="r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_records(filepath, rows):
    init_storage()
    headers = SCHEMAS[filepath]
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def generate_next_id(rows, id_field, prefix):
    """Safely generate next sequential ID even after deletions."""
    max_num = 0
    for row in rows:
        val = row.get(id_field, "")
        if val.startswith(prefix) and val[len(prefix):].isdigit():
            max_num = max(max_num, int(val[len(prefix):]))
    return f"{prefix}{max_num + 1:03d}"


def prompt_float(prompt_text, allow_blank=False):
    while True:
        raw = input(prompt_text).strip()
        if allow_blank and raw == "":
            return None
        try:
            val = float(raw)
            if val < 0:
                print("Value cannot be negative.")
                continue
            return val
        except ValueError:
            print("Enter a valid number.")


def prompt_choice(prompt_text, choices, allow_custom=False, default=None):
    print(f"\n{prompt_text}")
    for i, opt in enumerate(choices, 1):
        print(f"  {i}. {opt}")
    if allow_custom:
        print(f"  {len(choices) + 1}. Other (custom)")

    while True:
        suffix = f" [Enter for '{default}']" if default else ""
        raw = input(f"Select option{suffix}: ").strip()
        if raw == "" and default:
            return default
        if raw.isdigit():
            idx = int(raw)
            if 1 <= idx <= len(choices):
                return choices[idx - 1]
            if allow_custom and idx == len(choices) + 1:
                custom = input("Enter custom value: ").strip()
                if custom:
                    return custom
        print("Invalid choice. Try again.")


# --- Integration Helpers (For Parts B, C, and D to Import) ---
def get_farmer(farmer_id):
    for row in load_records(FARMERS_FILE):
        if row["farmer_id"].upper() == farmer_id.strip().upper():
            return row
    return None


def get_owner(owner_id):
    for row in load_records(OWNERS_FILE):
        if row["owner_id"].upper() == owner_id.strip().upper():
            return row
    return None


def get_equipment(equipment_id):
    for row in load_records(EQUIPMENT_FILE):
        if row["equipment_id"].upper() == equipment_id.strip().upper():
            return row
    return None


def set_equipment_availability(equipment_id, availability, condition=None):
    """Used by Part B on booking/return and by Maintenance tracking."""
    if availability not in AVAILABILITY_STATES:
        raise ValueError(f"Availability must be one of {AVAILABILITY_STATES}")
    rows = load_records(EQUIPMENT_FILE)
    updated = False
    for row in rows:
        if row["equipment_id"].upper() == equipment_id.strip().upper():
            row["availability"] = availability
            if condition:
                row["condition"] = condition
            updated = True
            break
    if updated:
        save_records(EQUIPMENT_FILE, rows)
    return updated


# ==========================================
# 1 & 2. FARMER MANAGEMENT (CRUD)
# ==========================================
def add_farmer():
    rows = load_records(FARMERS_FILE)
    auto_id = generate_next_id(rows, "farmer_id", "F")
    farmer_id = input(f"Farmer ID [Enter for {auto_id}]: ").strip().upper() or auto_id

    if any(r["farmer_id"].upper() == farmer_id for r in rows):
        print(f"Error: Farmer ID '{farmer_id}' already exists.")
        return

    name = input("Farmer Name: ").strip()
    contact = input("Contact Number: ").strip()
    address = input("Address: ").strip()

    if not name or not contact:
        print("Error: Name and Contact Number are required.")
        return

    rows.append({
        "farmer_id": farmer_id,
        "name": name,
        "contact": contact,
        "address": address,
    })
    save_records(FARMERS_FILE, rows)
    print(f"Farmer registered successfully with ID: {farmer_id}")


def view_all_farmers():
    rows = load_records(FARMERS_FILE)
    if not rows:
        print("No farmers registered.")
        return
    print(f"\n{'ID':<8} {'Name':<20} {'Contact':<15} {'Address'}")
    print("-" * 65)
    for r in rows:
        print(f"{r['farmer_id']:<8} {r['name']:<20} {r['contact']:<15} {r['address']}")


def search_farmer():
    query = input("Search by Farmer ID or Name: ").strip().lower()
    rows = load_records(FARMERS_FILE)
    matches = [
        r for r in rows
        if query in r["farmer_id"].lower() or query in r["name"].lower()
    ]
    if not matches:
        print("No matching farmer records found.")
        return
    print(f"\n{'ID':<8} {'Name':<20} {'Contact':<15} {'Address'}")
    print("-" * 65)
    for r in matches:
        print(f"{r['farmer_id']:<8} {r['name']:<20} {r['contact']:<15} {r['address']}")


def update_farmer():
    rows = load_records(FARMERS_FILE)
    farmer_id = input("Enter Farmer ID to update: ").strip().upper()
    for r in rows:
        if r["farmer_id"].upper() == farmer_id:
            print("Press Enter to keep the current value.")
            r["name"] = input(f"Name [{r['name']}]: ").strip() or r["name"]
            r["contact"] = input(f"Contact [{r['contact']}]: ").strip() or r["contact"]
            r["address"] = input(f"Address [{r['address']}]: ").strip() or r["address"]
            save_records(FARMERS_FILE, rows)
            print(f"Farmer '{farmer_id}' updated successfully.")
            return
    print(f"Farmer ID '{farmer_id}' not found.")


def delete_farmer():
    rows = load_records(FARMERS_FILE)
    farmer_id = input("Enter Farmer ID to delete: ").strip().upper()
    new_rows = [r for r in rows if r["farmer_id"].upper() != farmer_id]
    if len(new_rows) == len(rows):
        print(f"Farmer ID '{farmer_id}' not found.")
        return
    save_records(FARMERS_FILE, new_rows)
    print(f"Farmer '{farmer_id}' deleted successfully.")


# ==========================================
# 5. EQUIPMENT OWNER MANAGEMENT
# ==========================================
def add_owner():
    rows = load_records(OWNERS_FILE)
    auto_id = generate_next_id(rows, "owner_id", "O")
    owner_id = input(f"Owner ID [Enter for {auto_id}]: ").strip().upper() or auto_id

    if any(r["owner_id"].upper() == owner_id for r in rows):
        print(f"Error: Owner ID '{owner_id}' already exists.")
        return None

    name = input("Owner Name: ").strip()
    contact = input("Contact Number: ").strip()
    address = input("Address: ").strip()

    if not name or not contact:
        print("Error: Name and Contact Number are required.")
        return None

    rows.append({
        "owner_id": owner_id,
        "name": name,
        "contact": contact,
        "address": address,
    })
    save_records(OWNERS_FILE, rows)
    print(f"Owner registered successfully with ID: {owner_id}")
    return owner_id


def view_all_owners():
    rows = load_records(OWNERS_FILE)
    if not rows:
        print("No equipment owners registered.")
        return
    print(f"\n{'ID':<8} {'Name':<20} {'Contact':<15} {'Address'}")
    print("-" * 65)
    for r in rows:
        print(f"{r['owner_id']:<8} {r['name']:<20} {r['contact']:<15} {r['address']}")


def update_owner():
    rows = load_records(OWNERS_FILE)
    owner_id = input("Enter Owner ID to update: ").strip().upper()
    for r in rows:
        if r["owner_id"].upper() == owner_id:
            print("Press Enter to keep the current value.")
            r["name"] = input(f"Name [{r['name']}]: ").strip() or r["name"]
            r["contact"] = input(f"Contact [{r['contact']}]: ").strip() or r["contact"]
            r["address"] = input(f"Address [{r['address']}]: ").strip() or r["address"]
            save_records(OWNERS_FILE, rows)
            print(f"Owner '{owner_id}' updated successfully.")
            return
    print(f"Owner ID '{owner_id}' not found.")


# ==========================================
# 3 & 4. EQUIPMENT MANAGEMENT
# ==========================================
def add_equipment():
    rows = load_records(EQUIPMENT_FILE)
    auto_id = generate_next_id(rows, "equipment_id", "E")
    eq_id = input(f"Equipment ID [Enter for {auto_id}]: ").strip().upper() or auto_id

    if any(r["equipment_id"].upper() == eq_id for r in rows):
        print(f"Error: Equipment ID '{eq_id}' already exists.")
        return

    eq_type = prompt_choice("Equipment Category:", EQUIPMENT_TYPES, allow_custom=True)
    name = input(f"Equipment Model/Name (e.g., Mahindra 575 {eq_type}): ").strip()
    if not name:
        print("Error: Equipment name is required.")
        return

    # Link to an existing owner or register a new one on the spot
    view_all_owners()
    owner_id = input("\nEnter existing Owner ID (or leave blank to register new owner): ").strip().upper()
    if not owner_id:
        owner_id = add_owner()
        if not owner_id:
            return
    owner = get_owner(owner_id)
    if not owner:
        print(f"Error: Owner ID '{owner_id}' does not exist.")
        return

    daily_rate = prompt_float("Daily Rate (INR): ")
    availability = prompt_choice("Availability Status:", AVAILABILITY_STATES, default="Available")
    condition = prompt_choice("Equipment Condition:", CONDITION_STATES, default="Good")

    rows.append({
        "equipment_id": eq_id,
        "name": name,
        "category": eq_type,
        "owner_name": owner["name"],
        "owner_contact": owner["contact"],
        "daily_rate": f"{daily_rate:.2f}",
        "availability": availability,
        "condition": condition,
    })
    save_records(EQUIPMENT_FILE, rows)
    print(f"Equipment '{name}' added with ID: {eq_id}")


def view_all_equipment():
    rows = load_records(EQUIPMENT_FILE)
    if not rows:
        print("No equipment records found.")
        return
    print(
        f"\n{'ID':<7} {'Name':<22} {'Category':<16} {'Owner':<18} {'Contact':<13} "
        f"{'Rate/Day':<10} {'Availability':<13} {'Condition'}"
    )
    print("-" * 115)
    for r in rows:
        print(
            f"{r['equipment_id']:<7} {r['name']:<22} {r['category']:<16} "
            f"{r['owner_name']:<18} {r['owner_contact']:<13} {r['daily_rate']:<10} "
            f"{r['availability']:<13} {r['condition']}"
        )


def search_equipment():
    query = input("Search by Equipment ID, Category, Name, or Availability: ").strip().lower()
    rows = load_records(EQUIPMENT_FILE)
    matches = [
        r for r in rows
        if query in r["equipment_id"].lower()
        or query in r["category"].lower()
        or query in r["name"].lower()
        or query in r["availability"].lower()
    ]
    if not matches:
        print("No matching equipment found.")
        return
    print(
        f"\n{'ID':<7} {'Name':<22} {'Category':<16} {'Owner':<18} {'Contact':<13} "
        f"{'Rate/Day':<10} {'Availability':<13} {'Condition'}"
    )
    print("-" * 115)
    for r in matches:
        print(
            f"{r['equipment_id']:<7} {r['name']:<22} {r['category']:<16} "
            f"{r['owner_name']:<18} {r['owner_contact']:<13} {r['daily_rate']:<10} "
            f"{r['availability']:<13} {r['condition']}"
        )


def update_equipment():
    rows = load_records(EQUIPMENT_FILE)
    eq_id = input("Enter Equipment ID to update: ").strip().upper()
    for r in rows:
        if r["equipment_id"].upper() == eq_id:
            print("Press Enter to keep the current value.")
            r["name"] = input(f"Name [{r['name']}]: ").strip() or r["name"]
            new_rate = prompt_float(f"Daily Rate [{r['daily_rate']}]: ", allow_blank=True)
            if new_rate is not None:
                r["daily_rate"] = f"{new_rate:.2f}"
            r["availability"] = prompt_choice(
                "Availability:", AVAILABILITY_STATES, default=r["availability"]
            )
            r["condition"] = prompt_choice(
                "Condition:", CONDITION_STATES, default=r["condition"]
            )
            save_records(EQUIPMENT_FILE, rows)
            print(f"Equipment '{eq_id}' updated successfully.")
            return
    print(f"Equipment ID '{eq_id}' not found.")


def delete_equipment():
    rows = load_records(EQUIPMENT_FILE)
    eq_id = input("Enter Equipment ID to delete: ").strip().upper()
    new_rows = [r for r in rows if r["equipment_id"].upper() != eq_id]
    if len(new_rows) == len(rows):
        print(f"Equipment ID '{eq_id}' not found.")
        return
    save_records(EQUIPMENT_FILE, new_rows)
    print(f"Equipment '{eq_id}' deleted successfully.")


# ==========================================
# 6. EQUIPMENT MAINTENANCE HISTORY
# ==========================================
def add_maintenance_record():
    eq_id = input("Enter Equipment ID: ").strip().upper()
    eq = get_equipment(eq_id)
    if not eq:
        print(f"Error: Equipment ID '{eq_id}' not found.")
        return

    rows = load_records(MAINTENANCE_FILE)
    maint_id = generate_next_id(rows, "maintenance_id", "M")
    today_str = date.today().isoformat()
    maint_date = input(f"Date (YYYY-MM-DD) [Enter for {today_str}]: ").strip() or today_str
    description = input("Maintenance Description (e.g., Oil change, blade replacement): ").strip()
    if not description:
        print("Error: Description is required.")
        return

    cost = prompt_float("Maintenance Cost (INR): ")
    status = prompt_choice("Maintenance Status:", MAINTENANCE_STATUSES, default="Pending")

    rows.append({
        "maintenance_id": maint_id,
        "equipment_id": eq_id,
        "date": maint_date,
        "description": description,
        "cost": f"{cost:.2f}",
        "status": status,
    })
    save_records(MAINTENANCE_FILE, rows)

    # Keep equipment status synchronized automatically
    if status == "Pending":
        new_avail = "Rented" if eq["availability"] == "Rented" else "Maintenance"
        set_equipment_availability(eq_id, new_avail, "Needs Maintenance")
    elif status == "Completed" and eq["availability"] != "Rented":
        set_equipment_availability(eq_id, "Available", "Good")

    print(f"Maintenance record '{maint_id}' logged for {eq_id}.")


def update_maintenance_status():
    rows = load_records(MAINTENANCE_FILE)
    maint_id = input("Enter Maintenance ID to update: ").strip().upper()
    for r in rows:
        if r["maintenance_id"].upper() == maint_id:
            new_status = prompt_choice("New Status:", MAINTENANCE_STATUSES, default=r["status"])
            r["status"] = new_status
            new_cost = prompt_float(f"Cost [{r['cost']}]: ", allow_blank=True)
            if new_cost is not None:
                r["cost"] = f"{new_cost:.2f}"
            save_records(MAINTENANCE_FILE, rows)

            eq = get_equipment(r["equipment_id"])
            if eq:
                if new_status == "Completed" and eq["availability"] != "Rented":
                    set_equipment_availability(r["equipment_id"], "Available", "Good")
                elif new_status == "Pending" and eq["availability"] != "Rented":
                    set_equipment_availability(r["equipment_id"], "Maintenance", "Needs Maintenance")
            print(f"Maintenance '{maint_id}' updated to '{new_status}'.")
            return
    print(f"Maintenance ID '{maint_id}' not found.")


def view_maintenance_history():
    eq_id = input("Enter Equipment ID (or leave blank for ALL records): ").strip().upper()
    rows = load_records(MAINTENANCE_FILE)
    if eq_id:
        rows = [r for r in rows if r["equipment_id"].upper() == eq_id]
    if not rows:
        print("No maintenance records found.")
        return

    print(f"\n{'M-ID':<7} {'Eq-ID':<7} {'Date':<12} {'Cost':<10} {'Status':<13} {'Description'}")
    print("-" * 80)
    for r in rows:
        print(
            f"{r['maintenance_id']:<7} {r['equipment_id']:<7} {r['date']:<12} "
            f"{r['cost']:<10} {r['status']:<13} {r['description']}"
        )


# ==========================================
# PART A MENU (Plugs directly into Part D)
# ==========================================
def part_a_menu():
    init_storage()
    while True:
        print("\n=== SmartFarm: Farmer & Equipment Management (Part A) ===")
        print("--- Farmers ---")
        print(" 1. Register Farmer")
        print(" 2. View All Farmers")
        print(" 3. Search Farmer")
        print(" 4. Update Farmer")
        print(" 5. Delete Farmer")
        print("--- Owners ---")
        print(" 6. Register Equipment Owner")
        print(" 7. View All Owners")
        print(" 8. Update Owner")
        print("--- Equipment ---")
        print(" 9. Add Equipment")
        print("10. View All Equipment")
        print("11. Search Equipment")
        print("12. Update Equipment")
        print("13. Delete Equipment")
        print("--- Maintenance ---")
        print("14. Log Maintenance Record")
        print("15. Update Maintenance Status")
        print("16. View Maintenance History")
        print(" 0. Back / Exit")

        choice = input("\nEnter choice: ").strip()
        actions = {
            "1": add_farmer,
            "2": view_all_farmers,
            "3": search_farmer,
            "4": update_farmer,
            "5": delete_farmer,
            "6": add_owner,
            "7": view_all_owners,
            "8": update_owner,
            "9": add_equipment,
            "10": view_all_equipment,
            "11": search_equipment,
            "12": update_equipment,
            "13": delete_equipment,
            "14": add_maintenance_record,
            "15": update_maintenance_status,
            "16": view_maintenance_history,
        }

        if choice == "0":
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    part_a_menu()
