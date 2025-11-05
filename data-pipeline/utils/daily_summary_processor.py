from db import get_connection

def get_all_daily_locker_summary():
    conn = get_connection()
    if not conn:
        return []

    cursor = conn.cursor()
    query = """
        WITH 
        campus_total_lockers AS (
            SELECT c.name AS campus, COUNT(l.id) AS total_lockers
            FROM "Campus" c
            JOIN "Building" b ON b."campusId" = c.id
            JOIN "Floor" f ON f."buildingId" = b.id
            JOIN "Locker" l ON l."floorId" = f.id
            GROUP BY c.name
        ),
        valid_subscriptions AS (
            SELECT 
                s."userId", 
                generate_series(s."startDate", s."endDate", interval '1 day')::date AS active_date
            FROM "Subscription" s
            WHERE s.active = TRUE AND s."paymentConfirmed" = TRUE
        ),
        today_usage AS (
            SELECT 
                ulh."userId",
                ulh."lockerId",
                ulh."createdAt"::date AS usage_date
            FROM "User_Locker_History" ulh
        ),
        campus_lockers AS (
            SELECT 
                c.name AS campus, 
                l.id AS locker_id
            FROM "Campus" c
            JOIN "Building" b ON b."campusId" = c.id
            JOIN "Floor" f ON f."buildingId" = b.id
            JOIN "Locker" l ON l."floorId" = f.id
        )
        SELECT
            tu.usage_date AS summary_date,
            cl.campus,
            ct.total_lockers AS total_locker,
            COUNT(DISTINCT tu."lockerId") AS total_use,
            CASE 
                WHEN ct.total_lockers = 0 THEN '0.0%'
                ELSE ROUND(100.0 * COUNT(DISTINCT tu."lockerId") / ct.total_lockers, 1)::TEXT || '%'
            END AS locker_utilization
        FROM today_usage tu
        JOIN valid_subscriptions vs 
            ON tu."userId" = vs."userId" 
            AND tu.usage_date = vs.active_date
        JOIN campus_lockers cl 
            ON cl.locker_id = tu."lockerId"
        JOIN campus_total_lockers ct 
            ON cl.campus = ct.campus
        GROUP BY tu.usage_date, cl.campus, ct.total_lockers
        ORDER BY tu.usage_date, cl.campus;
    """

    try:
        cursor.execute(query)
        rows = cursor.fetchall()
    except Exception as e:
        print("❌ Error executing query:", e)
        rows = []
    finally:
        cursor.close()
        conn.close()

    return rows

# --------- test ---------------
# if __name__ == "__main__":
#     print("\n🔍 Testing locker summary (dry run)...")
#     result = get_all_daily_locker_summary()
#
#     if not result:
#         print("❌ Empty result")
#     else:
#         print("\n📊 Results Preview:")
#         print(f"{'Date':<12} | {'Campus':<20} | {'Total Lockers':<12} | {'Uses':<6} | Utilization")
#         print("-" * 65)
#         for row in result:
#             date_str = row[0].strftime("%Y-%m-%d") if row[0] else "N/A"
#             campus = row[1] or "Unknown"
#             total_lockers = row[2]
#             uses = row[3]
#             utilization = row[4] if row[4] else "0.0%"
#             print(f"{date_str} | {campus:<20} | {total_lockers:<12} | {uses:<6} | {utilization}")
#
#     print("\n💡 Note: This is a dry run, database will not be modified")