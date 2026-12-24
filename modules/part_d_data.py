"""Part D: data management for the SmartFarm project."""
import csv  # reads and writes CSV files
import os  # works with folders and file paths
from datetime import date, datetime  # handles dates

# data/ sits next to the modules/ folder
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")  # full path of the data folder

# Exact headers from SCHEMA.md
HEADERS = {  # file name -> column names
    "farmers.csv": ["farmer_id", "name", "contact", "address"],  # farmer columns
    "equipment.csv": ["equipment_id", "name", "category", "owner_name", "owner_contact",  # equipment columns
                      "daily_rate", "availability", "condition"],  # equipment columns continued
    "bookings.csv": ["booking_id", "farmer_id", "equipment_id", "start_date", "return_date",  # booking columns
                     "actual_return_date", "base_charge", "transport_charge", "maintenance_charge",  # charge columns
                     "late_charge", "total_charge", "advance_paid", "pending_balance", "status"],  # payment columns
    "maintenance.csv": ["maintenance_id", "equipment_id", "date", "description", "cost", "status"],  # service columns
}  # end of the dictionary


def _path(filename):  # helper: build a file's location
    """Full path of a file inside data/."""
    return os.path.join(DATA_DIR, filename)  # data folder + file name


def initialize_data_files():  # set up the CSV files
    """Create any missing or empty CSV file with its header row."""
    os.makedirs(DATA_DIR, exist_ok=True)  # create the folder if needed
    for filename, fieldnames in HEADERS.items():  # go through each file
        path = _path(filename)  # where the file is
        if not os.path.exists(path) or os.path.getsize(path) == 0:  # missing or empty
            save_csv(filename, fieldnames, [])  # write only the header row


def load_csv(filename):  # read a CSV file
    """Return the rows of a CSV file as a list of dictionaries."""
    if not os.path.exists(_path(filename)):  # no such file
        return []  # give back an empty list
    with open(_path(filename), newline="", encoding="utf-8-sig") as file:  # open for reading
        return list(csv.DictReader(file))  # each row becomes a dictionary


def save_csv(filename, fieldnames, rows):  # overwrite a CSV file
    """Overwrite a CSV file with a header and the given rows."""
    os.makedirs(DATA_DIR, exist_ok=True)  # create the folder if needed
    with open(_path(filename), "w", newline="", encoding="utf-8") as file:  # "w" replaces the content
        writer = csv.DictWriter(file, fieldnames=fieldnames)  # writer for dictionaries
        writer.writeheader()  # write the column names
        writer.writerows(rows)  # write all rows


def append_csv(filename, fieldnames, row):  # add one row at the end
    """Add one row, writing the header first if the file is new or empty."""
    os.makedirs(DATA_DIR, exist_ok=True)  # create the folder if needed
    path = _path(filename)  # where the file is
    new_file = not os.path.exists(path) or os.path.getsize(path) == 0  # does it need a header?
    needs_newline = False  # assume the last line is complete
    if not new_file:  # file already has content
        with open(path, "rb") as file:  # open as raw bytes
            file.seek(-1, os.SEEK_END)  # jump to the last byte
            needs_newline = file.read(1) != b"\n"  # is the final line break missing?
    with open(path, "a", newline="", encoding="utf-8") as file:  # "a" means append
        if needs_newline:  # last line was not ended
            file.write("\n")  # add the line break
        writer = csv.DictWriter(file, fieldnames=fieldnames)  # writer for dictionaries
        if new_file:  # brand new file
            writer.writeheader()  # write the column names
        writer.writerow(row)  # write the new row


def _display(rows):  # helper: print a table
    """Print rows as an aligned table."""
    if not rows:  # nothing to show
        print("No records found.")  # tell the user
        return  # leave this function
    columns = list(rows[0])  # column names from the first row
    widths = {c: max(len(c), *(len(r[c] or "") for r in rows)) for c in columns}  # widest text in each column
    print(" | ".join(c.ljust(widths[c]) for c in columns))  # print headings
    print("-+-".join("-" * widths[c] for c in columns))  # print a divider
    for row in rows:  # each record
        print(" | ".join((row[c] or "").ljust(widths[c]) for c in columns))  # print it aligned


def search_bookings():  # find bookings by an ID
    """Search bookings by farmer_id or booking_id."""
    key = input("Enter farmer ID or booking ID: ").strip().lower()  # read the ID, ignore capitals
    if not key:  # nothing typed
        print("Please enter an ID.")  # ask for one
        return  # leave this function
    _display([b for b in load_csv("bookings.csv")  # show the bookings
              if key in ((b.get("farmer_id") or "").lower(), (b.get("booking_id") or "").lower())])  # where either ID matches


def _days_rented(booking):  # helper: length of one rental
    """Days between start and return (at least 1). Active with no return date: up to today."""
    start = datetime.strptime(booking["start_date"], "%Y-%m-%d").date()  # text to start date
    if booking.get("return_date"):  # a return date exists
        end = datetime.strptime(booking["return_date"], "%Y-%m-%d").date()  # text to return date
    elif (booking.get("status") or "").lower() == "active":  # still rented out
        end = max(start, date.today())  # count up to today
    else:  # otherwise
        raise ValueError("missing return date")  # report bad data
    if end < start:  # dates in the wrong order
        raise ValueError("return date before start date")  # report bad data
    return max(1, (end - start).days)  # at least 1 day


def equipment_utilization_report():  # usage of each machine
    """Total bookings and days rented per equipment_id."""
    report = {}  # equipment ID -> [bookings, days]
    skipped = 0  # counts rows with bad data
    for booking in load_csv("bookings.csv"):  # go through all bookings
        totals = report.setdefault(booking.get("equipment_id") or "Unknown", [0, 0])  # get or create this machine's totals
        totals[0] += 1  # one more booking
        try:  # this part might fail
            totals[1] += _days_rented(booking)  # add its days
        except (KeyError, TypeError, ValueError):  # if the data is bad
            skipped += 1  # count the problem
    if not report:  # there were no bookings
        print("No bookings yet.")  # tell the user
        return  # leave this function
    print(f"{'equipment_id':<15}{'bookings':>10}{'days':>8}")  # headings (< left, > right)
    for equipment_id, (count, days) in sorted(report.items()):  # in ID order
        print(f"{equipment_id:<15}{count:>10}{days:>8}")  # one line per machine
    if skipped:  # some rows had problems
        print(f"Note: days not counted for {skipped} booking(s) with invalid dates.")  # warn the user


def view_historical_records():  # all rentals, past and present
    """Show every booking, Active and Completed."""
    _display(load_csv("bookings.csv"))  # show every booking


def part_d_menu():  # Part D menu
    """Menu loop; returning goes back to the main menu."""
    actions = {"1": search_bookings, "2": equipment_utilization_report,  # choice -> function
               "3": view_historical_records}  # third choice
    while True:  # repeat until the user goes back
        print("\n--- Data Management ---")  # title
        print("1. Search bookings\n2. Equipment utilization report")  # options 1 and 2
        print("3. Historical rental records\n0. Return to main menu")  # options 3 and 0
        choice = input("Choice: ").strip()  # read the choice
        if choice == "0":  # 0 means go back
            return  # leave this function
        if choice in actions:  # is it a valid option?
            actions[choice]()  # run the chosen function
        else:  # otherwise
            print("Invalid choice.")  # warn the user


if __name__ == "__main__":  # true only when this file is run directly
    initialize_data_files()  # create missing CSV files
    part_d_menu()  # start the menu
