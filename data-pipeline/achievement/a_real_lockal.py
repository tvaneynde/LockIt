from db import get_connection


def award_real_lockal_achievement():
    print("🔍 Checking A Real Lockal Achievement...")

    conn = get_connection()
    if not conn:
        return

    cursor = conn.cursor()

    try:
        cursor.execute("""
                       SELECT id
                       FROM "Achievement"
                       WHERE title = 'A Real Lockal'
                       """)
        achievement_row = cursor.fetchone()
        if not achievement_row:
            print("⚠️ 'A Real Lockal' achievement not found.")
            return

        achievement_id = achievement_row[0]

        # 获取用户在每个校区使用过的locker数量
        cursor.execute("""
                       SELECT ulh."userId", c."id", COUNT(DISTINCT ulh."lockerId")
                       FROM "User_Locker_History" ulh
                                JOIN "Locker" l ON ulh."lockerId" = l."id"
                                JOIN "Floor" f ON l."floorId" = f."id"
                                JOIN "Building" b ON f."buildingId" = b."id"
                                JOIN "Campus" c ON b."campusId" = c."id"
                                JOIN "Subscription" s ON ulh."userId" = s."userId"
                       WHERE s.active = TRUE
                         AND s."paymentConfirmed" = TRUE
                       GROUP BY ulh."userId", c."id"
                       HAVING COUNT(DISTINCT ulh."lockerId") >= 50
                       """)

        for user_id, campus_id, count in cursor.fetchall():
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
                print(f"🏆 User {user_id} achieved A Real Lockal with {count} lockers in campus {campus_id}!")

        conn.commit()

    except Exception as e:
        print("❌ Error:", e)
        conn.rollback()
    finally:
        cursor.close()
        conn.close()