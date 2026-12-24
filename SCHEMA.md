# SmartFarm Data & Variable Contract

ALL modules must use these exact CSV filenames (inside `data/`), exact column headers, and Python `csv.DictReader` / `csv.DictWriter` keys. Do not rename any key.

## 1. `data/farmers.csv`
Columns: `farmer_id,name,contact,address`
- Example: `F001,Ramesh Kumar,9876543210,Mandya`

## 2. `data/equipment.csv`
Columns: `equipment_id,name,category,owner_name,owner_contact,daily_rate,availability,condition`
- `category`: Tractor | Harvester | Seed Drill | Irrigation Pump
- `availability`: Available | Rented | Maintenance
- `condition`: Good | Fair | Needs Maintenance

## 3. `data/bookings.csv`
Columns: `booking_id,farmer_id,equipment_id,start_date,return_date,actual_return_date,base_charge,transport_charge,maintenance_charge,late_charge,total_charge,advance_paid,pending_balance,status`
- Dates format: `YYYY-MM-DD`
- `status`: Active | Completed

## 4. `data/maintenance.csv`
Columns: `maintenance_id,equipment_id,date,description,cost,status`
- `status`: Pending | Completed

## 5. Shared Helper Functions (in `modules/part_d_data.py`)
- `load_csv(filename)` -> returns list of dicts
- `save_csv(filename, fieldnames, rows)` -> overwrites CSV
- `append_csv(filename, fieldnames, row)` -> appends one dict
