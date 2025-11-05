from db import get_connection

# 单日操作同一储物柜25次
def award_lockaholic_achievement():
    print("🔍 Checking Lockaholic Achievement...")

    conn = get_connection()
    if not conn:
        return

    cursor = conn.cursor()

    try:
        cursor.execute("""
                       SELECT id
                       FROM "Achievement"
                       WHERE title = 'Lockaholic'
                       """)
        achievement_row = cursor.fetchone()
        if not achievement_row:
            print("⚠️ 'Lockaholic' achievement not found.")
            return

        achievement_id = achievement_row[0]

        # 获取每日操作统计
        cursor.execute("""
                       SELECT ulh."userId", ulh."lockerId", DATE (ulh."createdAt"), COUNT (*)
                       FROM "User_Locker_History" ulh
                           JOIN "Subscription" s
                       ON ulh."userId" = s."userId"
                       WHERE s.active = TRUE AND s."paymentConfirmed" = TRUE
                       GROUP BY ulh."userId", ulh."lockerId", DATE (ulh."createdAt")
                       HAVING COUNT (*) >= 25
                       """)

        for user_id, locker_id, date, count in cursor.fetchall():
            # 检查是否已存在
            cursor.execute("""
                           SELECT 1
                           FROM "User_Achievement"
                           WHERE "userId" = %s
                             AND "achievementId" = %s
                           """, (user_id, achievement_id))
            if not cursor.fetchone():
                cursor.execute("""
                               INSERT INTO "User_Achievement" ("userId", "achievementId")
                               VALUES (%s, %s)
                               """, (user_id, achievement_id))
                print(f"🏆 User {user_id} achieved Lockaholic with {count} actions on {date}!")

        conn.commit()

    except Exception as e:
        print("❌ Error:", e)
        conn.rollback()
    finally:
        cursor.close()
        conn.close()