from modules.part_a_management import part_a_menu
from modules.part_b_booking import part_b_menu
from modules.part_c_analytics import part_c_menu
from modules.part_d_data import initialize_data_files, part_d_menu


def main():
    initialize_data_files()
    while True:
        print("\n=== SmartFarm Equipment Rental System ===")
        print("1. Farmer & Equipment Management (Part A)")
        print("2. Booking & Return (Part B)")
        print("3. Analytics & Reports (Part C)")
        print("4. Data Management (Part D)")
        print("0. Exit")

        choice = input("Enter choice: ").strip()
        if choice == "1":
            part_a_menu()
        elif choice == "2":
            part_b_menu()
        elif choice == "3":
            part_c_menu()
        elif choice == "4":
            part_d_menu()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
