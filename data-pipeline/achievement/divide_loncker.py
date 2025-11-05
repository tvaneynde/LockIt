from db import get_connection

# 连续使用25个不同的储物柜
def award_divide_and_loncker_achievement():
    print("🔍 Checking Divide & Loncker Achievement...")

    conn = get_connection()
    if not conn:
        return

    cursor = conn.cursor()

    try:
        # 获取成就ID
        cursor.execute("""
                       SELECT id
                       FROM "Achievement"
                       WHERE title = 'Divide & Loncker'
                       """)
        achievement_row = cursor.fetchone()
        if not achievement_row:
            print("⚠️ 'Divide & Loncker' achievement not found.")
            return

        achievement_id = achievement_row[0]

        # 获取用户历史记录（按时间排序）
        cursor.execute("""
                       SELECT ulh."userId", ulh."lockerId"
                       FROM "User_Locker_History" ulh
                                JOIN "Subscription" s ON s."userId" = ulh."userId"
                       WHERE s.active = TRUE
                         AND s."paymentConfirmed" = TRUE
                       ORDER BY ulh."userId", ulh."createdAt"
                       """)
        rows = cursor.fetchall()

        # 按用户分组
        from collections import defaultdict
        user_sequences = defaultdict(list)
        for user_id, locker_id in rows:
            user_sequences[user_id].append(locker_id)

        # 检查连续25个不同locker
        for user_id, sequence in user_sequences.items():
            unique_lockers = []
            achieved = False

            for locker_id in sequence:
                if locker_id in unique_lockers:
                    # 重置计数器
                    unique_lockers = [locker_id]
                else:
                    unique_lockers.append(locker_id)

                    if len(unique_lockers) >= 25:
                        achieved = True
                        break

            if achieved:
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
                    print(f"🏆 User {user_id} achieved Divide & Loncker!")

        conn.commit()

    except Exception as e:
        print("❌ Error:", e)
        conn.rollback()
    finally:
        cursor.close()
        conn.close()