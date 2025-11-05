from db import get_connection

# 总共使用100个储物柜
def award_vini_vidi_locavi_achievement():
    print("🔍 Checking Vini, Vidi, Locavi Achievement...")

    conn = get_connection()
    if not conn:
        return

    cursor = conn.cursor()

    try:
        cursor.execute("""
                       SELECT id
                       FROM "Achievement"
                       WHERE title = 'Vini, Vidi, Locavi'
                       """)
        achievement_row = cursor.fetchone()
        if not achievement_row:
            print("⚠️ 'Vini, Vidi, Locavi' achievement not found.")
            return

        achievement_id = achievement_row[0]

        # 获取所有用户使用过的不同locker数量
        cursor.execute("""
                       SELECT ulh."userId", COUNT(DISTINCT ulh."lockerId") as locker_count
                       FROM "User_Locker_History" ulh
                                JOIN "Subscription" s ON s."userId" = ulh."userId"
                       WHERE s.active = TRUE
                         AND s."paymentConfirmed" = TRUE
                       GROUP BY ulh."userId"
                       HAVING COUNT(DISTINCT ulh."lockerId") >= 100
                       """)

        for user_id, count in cursor.fetchall():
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
                print(f"🏆 User {user_id} achieved Vini, Vidi, Locavi with {count} lockers!")

        conn.commit()

    except Exception as e:
        print("❌ Error:", e)
        conn.rollback()
    finally:
        cursor.close()
        conn.close()