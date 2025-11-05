from utils.daily_summary_processor import get_all_daily_locker_summary
from utils.writer import write_summary_to_db
from datetime import datetime


def main():
    rows = get_all_daily_locker_summary()

    print("\n📊 Daily Locker Summary Preview:")
    print(f"{'Date':<12} | {'Campus':<20} | {'Total Lockers':<12} | {'Total Use':<10} | Utilization")
    print("-" * 75)
    for row in rows:
        date_str = row[0].strftime("%Y-%m-%d") if isinstance(row[0], datetime) else str(row[0])
        campus = row[1] or "Unknown"
        total_lockers = row[2]
        total_use = row[3]
        utilization = row[4] if len(row) > 4 else "N/A"

        print(f"{date_str:<12} | {campus:<20} | {total_lockers:<12} | {total_use:<10} | {utilization}")


    write_summary_to_db(rows)

if __name__ == "__main__":
    main()