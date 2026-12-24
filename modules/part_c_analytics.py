"""Part C: analytics and reports for the SmartFarm project.

Column names are ASSUMED (see HEADERS in part-d.py); check them against SCHEMA.md.
"""
import importlib  # lets us load a file with a hyphen in its name
from datetime import datetime  # converts text to dates

try:  # this part might fail
    part_d = importlib.import_module("modules.part-d")  # load Part D from the project folder
except ImportError:  # if this file was run directly
    part_d = importlib.import_module("part-d")  # load Part D from this folder
initialize_data_files = part_d.initialize_data_files  # reuse Part D's setup function
load_csv = part_d.load_csv  # reuse Part D's reader


def _text(row, column):  # helper: clean a value
    """Lower-case value of a column, or an empty string."""
    return (row.get(column) or "").strip().lower()  # no extra spaces, lower case


def available_equipment():  # C1
    """C1: total equipment available for rent."""
    free = [e for e in load_csv("equipment.csv") if _text(e, "availability") in ("available", "yes")]  # keep free machines
    print(f"Total equipment available: {len(free)}")  # show the count
    for e in free:  # each free machine
        print(f"  {e.get('equipment_id')}  {e.get('name')}  ({e.get('type')})")  # its details


def most_rented_equipment():  # C2
    """C2: most frequently rented equipment, including ties."""
    counts = {}  # equipment ID -> times rented
    for booking in load_csv("bookings.csv"):  # go through all bookings
        key = booking.get("equipment_id")  # which machine
        if key:  # ignore blank IDs
            counts[key] = counts.get(key, 0) + 1  # add one
    if not counts:  # no bookings
        print("No bookings yet.")  # tell the user
        return  # leave this function
    top = max(counts.values())  # highest count
    for key, count in counts.items():  # check each machine
        if count == top:  # include ties
            print(f"{key}: rented {count} time(s)")  # show it


def monthly_revenue():  # C3
    """C3: amount billed per month, based on the rental start date."""
    months = {}  # month -> amount
    skipped = 0  # counts bad rows
    for booking in load_csv("bookings.csv"):  # go through all bookings
        try:  # this part might fail
            month = datetime.strptime(booking["start_date"], "%Y-%m-%d").strftime("%Y-%m")  # keep year and month
            amount = float(booking["total_amount"])  # text to number
        except (KeyError, TypeError, ValueError):  # if the data is bad
            skipped += 1  # count the problem
            continue  # move on to the next booking
        months[month] = months.get(month, 0) + amount  # add to that month
    if not months:  # nothing to report
        print("No revenue data yet.")  # tell the user
    for month, amount in sorted(months.items()):  # oldest month first
        print(f"{month}: Rs {amount:.2f}")  # 2 decimal places
    if skipped:  # some rows had problems
        print(f"Note: {skipped} booking(s) skipped (bad date or amount).")  # warn the user


def active_and_completed_bookings():  # C4
    """C4: bookings grouped by status."""
    bookings = load_csv("bookings.csv")  # read bookings
    for status in ("active", "completed"):  # both types
        rows = [b for b in bookings if _text(b, "status") == status]  # bookings of this type
        print(f"\n{status.title()} bookings: {len(rows)}")  # heading with count
        for b in rows:  # each booking
            print(f"  {b.get('booking_id')}  farmer {b.get('farmer_id')}  "  # booking and farmer
                  f"equipment {b.get('equipment_id')}  from {b.get('start_date')}")  # machine and start date


def equipment_needing_maintenance():  # C5
    """C5: equipment in bad condition or under maintenance."""
    rows = [e for e in load_csv("equipment.csv")  # pick machines
            if _text(e, "condition") in ("poor", "damaged", "needs service")  # in bad condition
            or _text(e, "availability") == "maintenance"]  # or already in maintenance
    if not rows:  # none found
        print("No equipment needs maintenance.")  # tell the user
    for e in rows:  # each machine found
        print(f"{e.get('equipment_id')}  {e.get('name')}  condition: {e.get('condition')}")  # show it


def farmer_rental_report():  # C6
    """C6: rentals and billed amount for each farmer."""
    farmers = load_csv("farmers.csv")  # read farmers
    bookings = load_csv("bookings.csv")  # read bookings
    if not farmers:  # nobody registered
        print("No farmers registered.")  # tell the user
    for farmer in farmers:  # each farmer
        mine = [b for b in bookings if _text(b, "farmer_id") == _text(farmer, "farmer_id")]  # this farmer's bookings
        billed = 0  # running total
        for b in mine:  # each of their bookings
            try:  # this part might fail
                billed += float(b.get("total_amount") or 0)  # add the amount
            except ValueError:  # not a number
                print(f"  Invalid amount in booking {b.get('booking_id')}")  # warn the user
        print(f"{farmer.get('farmer_id')}  {farmer.get('name')}: "  # farmer details
              f"{len(mine)} rental(s), Rs {billed:.2f} billed")  # their totals


def part_c_menu():  # Part C menu
    """Menu loop; returning goes back to the main menu."""
    actions = {  # choice -> (label, function)
        "1": ("Available equipment", available_equipment),  # C1
        "2": ("Most rented equipment", most_rented_equipment),  # C2
        "3": ("Monthly revenue", monthly_revenue),  # C3
        "4": ("Active and completed bookings", active_and_completed_bookings),  # C4
        "5": ("Equipment needing maintenance", equipment_needing_maintenance),  # C5
        "6": ("Farmer-wise rental report", farmer_rental_report),  # C6
    }  # end of the dictionary
    while True:  # repeat until the user goes back
        print("\n--- Analytics and Reports ---")  # title
        for key, (label, _) in actions.items():  # each option
            print(f"{key}. {label}")  # show it
        print("0. Return to main menu")  # go back option
        choice = input("Choice: ").strip()  # read the choice
        if choice == "0":  # 0 means go back
            return  # leave this function
        if choice in actions:  # is it a valid option?
            actions[choice][1]()  # [1] is the function
        else:  # otherwise
            print("Invalid choice.")  # warn the user


if __name__ == "__main__":  # true only when this file is run directly
    initialize_data_files()  # create missing CSV files
    part_c_menu()  # start the menu
