from db import get_connection

def write_summary_to_db(rows):
    if not rows:
        print("⚠️ No data to write.")
        return

    conn = get_connection()
    if not conn:
        return

    cursor = conn.cursor()

    insert_query = """
    INSERT INTO "Daily_Locker_Summary" (  
        summary_date, 
        campus, 
        total_lockers,  
        total_use, 
        locker_utilization
    )
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (summary_date, campus) DO UPDATE
    SET total_lockers = EXCLUDED.total_lockers,  
        total_use = EXCLUDED.total_use,
        locker_utilization = EXCLUDED.locker_utilization;
    """

    try:
        for row in rows:
            cursor.execute(insert_query, (
                row[0],  # date
                row[1],  # campus
                row[2],  # total_lockers
                row[3],  # total_use
                row[4]   # utilization
            ))
        conn.commit()
        print(f"✅ Successfully wrote {len(rows)} records to Daily_Locker_Summary table.")
    except Exception as e:
        print("❌ Error writing to database:", e)
        conn.rollback()
    finally:
        cursor.close()
        conn.close()