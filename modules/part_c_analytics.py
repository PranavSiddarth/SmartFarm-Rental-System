
import csv
import os
from datetime import datetime

# File paths defined in SCHEMA.md
FARMERS_FILE = "data/farmers.csv"
EQUIPMENT_FILE = "data/equipment.csv"
BOOKINGS_FILE = "data/bookings.csv"
MAINTENANCE_FILE = "data/maintenance.csv"


def total_available_equipment():
    # Check if the equipment file exists before trying to open it
    if not os.path.exists(EQUIPMENT_FILE):
        print("Error: data/equipment.csv not found.")
        return

    available_items = []
    has_rows = False

    # Read equipment records and collect items marked as Available
    with open(EQUIPMENT_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            print("data/equipment.csv is empty.")
            return

        for row in reader:
            has_rows = True
            availability = (row.get("availability") or "").strip()
            if availability == "Available":
                available_items.append(row)

    # Handle case where the CSV only has headers and no data rows
    if not has_rows:
        print("No equipment records found in data/equipment.csv.")
        return

    # Display all available equipment and the total count
    print("\n--- Available Equipment ---")
    if len(available_items) == 0:
        print("No equipment is currently available.")
    else:
        for item in available_items:
            equipment_id = (item.get("equipment_id") or "").strip()
            name = (item.get("name") or "").strip()
            category = (item.get("category") or "").strip()
            daily_rate = (item.get("daily_rate") or "").strip()
            condition = (item.get("condition") or "").strip()
            print(
                f"ID: {equipment_id} | Name: {name} | Category: {category} "
                f"| Daily Rate: {daily_rate} | Condition: {condition}"
            )

    print("Total Available Equipment:", len(available_items))


def most_frequently_rented_equipment():
    # Check if the bookings file exists before reading it
    if not os.path.exists(BOOKINGS_FILE):
        print("Error: data/bookings.csv not found.")
        return

    booking_counts = {}

    # Count how many times each equipment_id appears in bookings.csv
    with open(BOOKINGS_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            print("data/bookings.csv is empty.")
            return

        for row in reader:
            equipment_id = (row.get("equipment_id") or "").strip()
            if equipment_id != "":
                if equipment_id in booking_counts:
                    booking_counts[equipment_id] = booking_counts[equipment_id] + 1
                else:
                    booking_counts[equipment_id] = 1

    # Stop if there are no booking records
    if len(booking_counts) == 0:
        print("No booking records found in data/bookings.csv.")
        return

    # Find the highest booking count
    max_count = 0
    for equipment_id in booking_counts:
        if booking_counts[equipment_id] > max_count:
            max_count = booking_counts[equipment_id]

    # Load equipment names from equipment.csv if the file exists
    equipment_names = {}
    if os.path.exists(EQUIPMENT_FILE):
        with open(EQUIPMENT_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames:
                for row in reader:
                    eq_id = (row.get("equipment_id") or "").strip()
                    eq_name = (row.get("name") or "").strip()
                    if eq_id != "":
                        equipment_names[eq_id] = eq_name

    # Display the most frequently rented equipment (including ties)
    print("\n--- Most Frequently Rented Equipment ---")
    for equipment_id in booking_counts:
        if booking_counts[equipment_id] == max_count:
            if equipment_id in equipment_names and equipment_names[equipment_id] != "":
                name = equipment_names[equipment_id]
            else:
                name = "Unknown"
            print(
                f"Equipment ID: {equipment_id} | Name: {name} "
                f"| Times Rented: {max_count}"
            )


def monthly_rental_revenue():
    # Ask the user for a month and validate the YYYY-MM format
    month_input = input("Enter month (YYYY-MM): ").strip()
    if len(month_input) != 7 or month_input[4] != "-":
        print("Invalid format. Please enter the month as YYYY-MM.")
        return

    try:
        datetime.strptime(month_input, "%Y-%m")
    except ValueError:
        print("Invalid month. Please enter a valid month in YYYY-MM format.")
        return

    # Check if the bookings file exists before reading it
    if not os.path.exists(BOOKINGS_FILE):
        print("Error: data/bookings.csv not found.")
        return

    total_revenue = 0.0
    booking_count = 0
    has_rows = False

    # Sum total_charge for bookings whose start_date starts with the given YYYY-MM
    with open(BOOKINGS_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            print("data/bookings.csv is empty.")
            return

        for row in reader:
            has_rows = True
            start_date = (row.get("start_date") or "").strip()
            if start_date.startswith(month_input):
                charge_text = (row.get("total_charge") or "").strip()
                try:
                    charge = float(charge_text)
                except ValueError:
                    charge = 0.0
                total_revenue = total_revenue + charge
                booking_count = booking_count + 1

    # Display the monthly revenue summary
    print("\n--- Monthly Rental Revenue ---")
    if not has_rows:
        print("No booking records found in data/bookings.csv.")
        return

    print("Month:", month_input)
    print("Matching Bookings:", booking_count)
    print(f"Total Revenue: {total_revenue:.2f}")


def display_bookings_by_status():
    # Check if the bookings file exists before reading it
    if not os.path.exists(BOOKINGS_FILE):
        print("Error: data/bookings.csv not found.")
        return

    active_bookings = []
    completed_bookings = []
    has_rows = False

    # Separate bookings into Active and Completed lists
    with open(BOOKINGS_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            print("data/bookings.csv is empty.")
            return

        for row in reader:
            has_rows = True
            status = (row.get("status") or "").strip()
            if status == "Active":
                active_bookings.append(row)
            elif status == "Completed":
                completed_bookings.append(row)

    # Stop if there are no data rows
    if not has_rows:
        print("No booking records found in data/bookings.csv.")
        return

    # Display all Active bookings and their count
    print("\n--- Active Bookings ---")
    if len(active_bookings) == 0:
        print("No active bookings found.")
    else:
        for booking in active_bookings:
            print(
                f"Booking ID: {(booking.get('booking_id') or '').strip()} | "
                f"Farmer ID: {(booking.get('farmer_id') or '').strip()} | "
                f"Equipment ID: {(booking.get('equipment_id') or '').strip()} | "
                f"Start: {(booking.get('start_date') or '').strip()} | "
                f"Return: {(booking.get('return_date') or '').strip()} | "
                f"Total: {(booking.get('total_charge') or '').strip()} | "
                f"Pending: {(booking.get('pending_balance') or '').strip()}"
            )
    print("Total Active Bookings:", len(active_bookings))

    # Display all Completed bookings and their count
    print("\n--- Completed Bookings ---")
    if len(completed_bookings) == 0:
        print("No completed bookings found.")
    else:
        for booking in completed_bookings:
            print(
                f"Booking ID: {(booking.get('booking_id') or '').strip()} | "
                f"Farmer ID: {(booking.get('farmer_id') or '').strip()} | "
                f"Equipment ID: {(booking.get('equipment_id') or '').strip()} | "
                f"Start: {(booking.get('start_date') or '').strip()} | "
                f"Actual Return: {(booking.get('actual_return_date') or '').strip()} | "
                f"Total: {(booking.get('total_charge') or '').strip()} | "
                f"Pending: {(booking.get('pending_balance') or '').strip()}"
            )
    print("Total Completed Bookings:", len(completed_bookings))


def equipment_requiring_maintenance():
    equipment_exists = os.path.exists(EQUIPMENT_FILE)
    maintenance_exists = os.path.exists(MAINTENANCE_FILE)

    # Stop if neither file exists
    if not equipment_exists and not maintenance_exists:
        print("Error: data/equipment.csv and data/maintenance.csv not found.")
        return

    # Collect equipment IDs that have Pending maintenance records
    pending_records = {}
    if maintenance_exists:
        with open(MAINTENANCE_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames:
                for row in reader:
                    status = (row.get("status") or "").strip()
                    equipment_id = (row.get("equipment_id") or "").strip()
                    description = (row.get("description") or "").strip()
                    if status == "Pending" and equipment_id != "":
                        if equipment_id in pending_records:
                            pending_records[equipment_id].append(description)
                        else:
                            pending_records[equipment_id] = [description]
    else:
        print("Warning: data/maintenance.csv not found. Checking equipment file only.")

    print("\n--- Equipment Requiring Maintenance ---")
    found_count = 0
    seen_ids = {}

    # Check equipment.csv for maintenance condition, status, or pending records
    if equipment_exists:
        with open(EQUIPMENT_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames:
                print("Warning: data/equipment.csv is empty.")
            else:
                for row in reader:
                    equipment_id = (row.get("equipment_id") or "").strip()
                    name = (row.get("name") or "").strip()
                    availability = (row.get("availability") or "").strip()
                    condition = (row.get("condition") or "").strip()
                    seen_ids[equipment_id] = True

                    reasons = []
                    if condition == "Needs Maintenance":
                        reasons.append("Condition is Needs Maintenance")
                    if availability == "Maintenance":
                        reasons.append("Availability is Maintenance")
                    if equipment_id in pending_records:
                        reasons.append("Pending maintenance record")

                    if len(reasons) > 0:
                        found_count = found_count + 1
                        reason_text = ", ".join(reasons)
                        print(
                            f"ID: {equipment_id} | Name: {name} "
                            f"| Reason: {reason_text}"
                        )
    else:
        print("Warning: data/equipment.csv not found. Checking maintenance file only.")

    # Also show any pending maintenance records whose equipment_id is not in equipment.csv
    for equipment_id in pending_records:
        if equipment_id not in seen_ids:
            found_count = found_count + 1
            print(
                f"ID: {equipment_id} | Name: Unknown (not in equipment.csv) "
                f"| Reason: Pending maintenance record"
            )

    if found_count == 0:
        print("No equipment currently requires maintenance.")
    else:
        print("Total Equipment Requiring Maintenance:", found_count)


def farmer_wise_rental_report():
    # Check if the farmers file exists before reading it
    if not os.path.exists(FARMERS_FILE):
        print("Error: data/farmers.csv not found.")
        return

    farmers_list = []
    booking_counts = {}
    total_billed = {}
    total_pending = {}

    # Read all farmers and initialize their report counters
    with open(FARMERS_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            print("data/farmers.csv is empty.")
            return

        for row in reader:
            farmer_id = (row.get("farmer_id") or "").strip()
            if farmer_id != "":
                farmers_list.append(row)
                booking_counts[farmer_id] = 0
                total_billed[farmer_id] = 0.0
                total_pending[farmer_id] = 0.0

    if len(farmers_list) == 0:
        print("No farmer records found in data/farmers.csv.")
        return

    # Read bookings and add totals to each matching farmer
    if os.path.exists(BOOKINGS_FILE):
        with open(BOOKINGS_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames:
                print("Note: data/bookings.csv is empty. Showing zeros for all farmers.")
            else:
                for row in reader:
                    farmer_id = (row.get("farmer_id") or "").strip()
                    if farmer_id in booking_counts:
                        booking_counts[farmer_id] = booking_counts[farmer_id] + 1

                        charge_text = (row.get("total_charge") or "").strip()
                        try:
                            charge = float(charge_text)
                        except ValueError:
                            charge = 0.0
                        total_billed[farmer_id] = total_billed[farmer_id] + charge

                        pending_text = (row.get("pending_balance") or "").strip()
                        try:
                            pending = float(pending_text)
                        except ValueError:
                            pending = 0.0
                        total_pending[farmer_id] = total_pending[farmer_id] + pending
    else:
        print("Note: data/bookings.csv not found. Showing zeros for all farmers.")

    # Print the report for each farmer
    print("\n--- Farmer-wise Rental Report ---")
    for farmer in farmers_list:
        farmer_id = (farmer.get("farmer_id") or "").strip()
        name = (farmer.get("name") or "").strip()
        print(
            f"Farmer ID: {farmer_id} | Name: {name} "
            f"| Bookings: {booking_counts[farmer_id]} "
            f"| Total Billed: {total_billed[farmer_id]:.2f} "
            f"| Pending Balance: {total_pending[farmer_id]:.2f}"
        )


def part_c_menu():
    # Simple menu loop for running analytics and reports
    while True:
        print("\n=== Analytics & Reports Menu ===")
        print("1. Total Available Equipment")
        print("2. Most Frequently Rented Equipment")
        print("3. Monthly Rental Revenue")
        print("4. Display Bookings by Status")
        print("5. Equipment Requiring Maintenance")
        print("6. Farmer-wise Rental Report")
        print("7. Back to Main Menu")

        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            total_available_equipment()
        elif choice == "2":
            most_frequently_rented_equipment()
        elif choice == "3":
            monthly_rental_revenue()
        elif choice == "4":
            display_bookings_by_status()
        elif choice == "5":
            equipment_requiring_maintenance()
        elif choice == "6":
            farmer_wise_rental_report()
        elif choice == "7":
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 7.")
