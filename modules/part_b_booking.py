import csv
import os
from datetime import datetime

# File paths defined in SCHEMA.md
FARMERS_FILE = "data/farmers.csv"
EQUIPMENT_FILE = "data/equipment.csv"
BOOKINGS_FILE = "data/bookings.csv"

# Column headers defined in SCHEMA.md
EQUIPMENT_FIELDS = [
    "equipment_id",
    "name",
    "category",
    "owner_name",
    "owner_contact",
    "daily_rate",
    "availability",
    "condition",
]

BOOKING_FIELDS = [
    "booking_id",
    "farmer_id",
    "equipment_id",
    "start_date",
    "return_date",
    "actual_return_date",
    "base_charge",
    "transport_charge",
    "maintenance_charge",
    "late_charge",
    "total_charge",
    "advance_paid",
    "pending_balance",
    "status",
]

# Fixed late return fee per day
LATE_FEE_PER_DAY = 200


def book_equipment():
    # Step 1: Check if farmers and equipment CSV files exist
    if not os.path.exists(FARMERS_FILE):
        print("Error: data/farmers.csv not found.")
        return
    if not os.path.exists(EQUIPMENT_FILE):
        print("Error: data/equipment.csv not found.")
        return

    # Step 2: Load farmers and verify farmer_id exists
    farmer_id = input("Enter Farmer ID: ").strip()
    farmer_exists = False
    with open(FARMERS_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["farmer_id"].strip() == farmer_id:
                farmer_exists = True
                break

    if not farmer_exists:
        print("Farmer ID not found in data/farmers.csv.")
        return

    # Step 3: Load equipment list and find the selected equipment
    equipment_list = []
    with open(EQUIPMENT_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            equipment_list.append(row)

    equipment_id = input("Enter Equipment ID: ").strip()
    selected_equipment = None
    for item in equipment_list:
        if item["equipment_id"].strip() == equipment_id:
            selected_equipment = item
            break

    if selected_equipment is None:
        print("Equipment ID not found in data/equipment.csv.")
        return

    # Step 4: Verify the selected equipment is Available
    if selected_equipment["availability"].strip() != "Available":
        print("Equipment is not available. Current status:", selected_equipment["availability"])
        return

    # Step 5: Generate the next booking_id (B001, B002, ...)
    max_num = 0
    if os.path.exists(BOOKINGS_FILE):
        with open(BOOKINGS_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                existing_id = row["booking_id"].strip()
                if existing_id.startswith("B") and existing_id[1:].isdigit():
                    num = int(existing_id[1:])
                    if num > max_num:
                        max_num = num

    next_num = max_num + 1
    booking_id = f"B{next_num:03d}"

    # Step 6: Take start_date and return_date and calculate number of rental days
    start_date_str = input("Enter Start Date (YYYY-MM-DD): ").strip()
    return_date_str = input("Enter Expected Return Date (YYYY-MM-DD): ").strip()

    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        return_date = datetime.strptime(return_date_str, "%Y-%m-%d").date()
    except ValueError:
        print("Invalid date format. Please use YYYY-MM-DD.")
        return

    days = (return_date - start_date).days
    if days <= 0:
        print("Return date must be after start date.")
        return

    # Step 7: Calculate base_charge using days and daily_rate
    try:
        daily_rate = float(selected_equipment["daily_rate"])
    except ValueError:
        print("Invalid daily rate in data/equipment.csv.")
        return

    base_charge = days * daily_rate
    print(f"Rental Days: {days}")
    print(f"Daily Rate: {daily_rate:.2f}")
    print(f"Base Charge: {base_charge:.2f}")

    # Step 8: Ask for additional charges and advance paid
    try:
        transport_charge = float(input("Enter Transport Charge: ").strip())
        maintenance_charge = float(input("Enter Maintenance Charge: ").strip())
        advance_paid = float(input("Enter Advance Paid: ").strip())
    except ValueError:
        print("Invalid number entered. Please enter numeric values.")
        return

    if transport_charge < 0 or maintenance_charge < 0 or advance_paid < 0:
        print("Charges and advance paid cannot be negative.")
        return

    # Step 9: Compute total_charge and pending_balance
    late_charge = 0.0
    total_charge = base_charge + transport_charge + maintenance_charge + late_charge
    pending_balance = total_charge - advance_paid

    # Step 10: Prepare the new booking record
    new_booking = {
        "booking_id": booking_id,
        "farmer_id": farmer_id,
        "equipment_id": equipment_id,
        "start_date": start_date_str,
        "return_date": return_date_str,
        "actual_return_date": "",
        "base_charge": round(base_charge, 2),
        "transport_charge": round(transport_charge, 2),
        "maintenance_charge": round(maintenance_charge, 2),
        "late_charge": round(late_charge, 2),
        "total_charge": round(total_charge, 2),
        "advance_paid": round(advance_paid, 2),
        "pending_balance": round(pending_balance, 2),
        "status": "Active",
    }

    # Step 11: Append the new booking to data/bookings.csv
    os.makedirs("data", exist_ok=True)
    file_exists = os.path.exists(BOOKINGS_FILE)
    is_empty = True
    if file_exists and os.path.getsize(BOOKINGS_FILE) > 0:
        is_empty = False

    with open(BOOKINGS_FILE, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=BOOKING_FIELDS)
        if not file_exists or is_empty:
            writer.writeheader()
        writer.writerow(new_booking)

    # Step 12: Update equipment availability to Rented in data/equipment.csv
    for item in equipment_list:
        if item["equipment_id"].strip() == equipment_id:
            item["availability"] = "Rented"
            break

    with open(EQUIPMENT_FILE, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=EQUIPMENT_FIELDS)
        writer.writeheader()
        writer.writerows(equipment_list)

    # Step 13: Display confirmation summary
    print("\n--- Booking Confirmed ---")
    print("Booking ID:", booking_id)
    print(f"Total Charge: {total_charge:.2f}")
    print(f"Advance Paid: {advance_paid:.2f}")
    print(f"Pending Balance: {pending_balance:.2f}")
    print("Status: Active")


def return_equipment():
    # Step 1: Check if bookings CSV file exists
    if not os.path.exists(BOOKINGS_FILE):
        print("Error: data/bookings.csv not found.")
        return

    # Step 2: Load all bookings from data/bookings.csv
    bookings_list = []
    with open(BOOKINGS_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            bookings_list.append(row)

    # Step 3: Look up the booking by booking_id and check it is Active
    booking_id = input("Enter Booking ID to return: ").strip()
    target_booking = None
    for row in bookings_list:
        if row["booking_id"].strip() == booking_id:
            target_booking = row
            break

    if target_booking is None:
        print("Booking ID not found.")
        return

    if target_booking["status"].strip() != "Active":
        print("This booking is not Active. Current status:", target_booking["status"])
        return

    # Step 4: Take actual_return_date and validate date format
    actual_return_str = input("Enter Actual Return Date (YYYY-MM-DD): ").strip()
    try:
        actual_return_date = datetime.strptime(actual_return_str, "%Y-%m-%d").date()
        expected_return_date = datetime.strptime(target_booking["return_date"].strip(), "%Y-%m-%d").date()
        start_date = datetime.strptime(target_booking["start_date"].strip(), "%Y-%m-%d").date()
    except ValueError:
        print("Invalid date format. Please use YYYY-MM-DD.")
        return

    if actual_return_date < start_date:
        print("Actual return date cannot be before start date.")
        return

    # Step 5: Calculate late_days and late_charge (200 per late day)
    late_days = (actual_return_date - expected_return_date).days
    if late_days > 0:
        late_charge = late_days * LATE_FEE_PER_DAY
    else:
        late_days = 0
        late_charge = 0.0

    # Step 6: Recalculate total_charge and pending_balance
    base_charge = float(target_booking["base_charge"])
    transport_charge = float(target_booking["transport_charge"])
    maintenance_charge = float(target_booking["maintenance_charge"])
    advance_paid = float(target_booking["advance_paid"])

    total_charge = base_charge + transport_charge + maintenance_charge + late_charge
    pending_balance = total_charge - advance_paid

    # Step 7: Update booking fields and mark status as Completed
    target_booking["actual_return_date"] = actual_return_str
    target_booking["late_charge"] = round(late_charge, 2)
    target_booking["total_charge"] = round(total_charge, 2)
    target_booking["pending_balance"] = round(pending_balance, 2)
    target_booking["status"] = "Completed"

    # Step 8: Save updated bookings list back to data/bookings.csv
    with open(BOOKINGS_FILE, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=BOOKING_FIELDS)
        writer.writeheader()
        writer.writerows(bookings_list)

    # Step 9: Set equipment availability back to Available in data/equipment.csv
    equipment_id = target_booking["equipment_id"].strip()
    equipment_updated = False
    if os.path.exists(EQUIPMENT_FILE):
        equipment_list = []
        with open(EQUIPMENT_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["equipment_id"].strip() == equipment_id:
                    row["availability"] = "Available"
                    equipment_updated = True
                equipment_list.append(row)

        if equipment_updated:
            with open(EQUIPMENT_FILE, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=EQUIPMENT_FIELDS)
                writer.writeheader()
                writer.writerows(equipment_list)
        else:
            print("Warning: Equipment ID not found in data/equipment.csv.")
    else:
        print("Warning: data/equipment.csv not found. Could not update availability.")

    # Step 10: Display return summary
    print("\n--- Equipment Returned ---")
    print("Booking ID:", booking_id)
    print("Equipment ID:", equipment_id)
    print("Late Days:", late_days)
    print(f"Late Charge: {late_charge:.2f}")
    print(f"Updated Total Charge: {total_charge:.2f}")
    print(f"Pending Balance: {pending_balance:.2f}")
    print("Status: Completed")


def part_b_menu():
    # Simple menu loop for booking and returning equipment
    while True:
        print("\n=== Booking & Return Menu ===")
        print("1. Book Equipment")
        print("2. Return Equipment")
        print("3. Back to Main Menu")

        choice = input("Enter your choice (1-3): ").strip()

        if choice == "1":
            book_equipment()
        elif choice == "2":
            return_equipment()
        elif choice == "3":
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")
