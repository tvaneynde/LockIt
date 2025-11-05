from db import get_connection
from collections import defaultdict

def award_true_love_achievement():
    print("🔍 Checking True Love Achievement...")

    conn = get_connection()
    if not conn:
        return

    cursor = conn.cursor()

    try:
        # Step 1: Get Achievement ID
        cursor.execute("""
            SELECT id FROM "Achievement"
            WHERE title = 'True Love'
        """)
        row = cursor.fetchone()
        if not row:
            print("⚠️ 'True Love' achievement not found.")
            return

        achievement_id = row[0]

        # Step 2: Get usage history for all valid users (subscription active and confirmed)
        cursor.execute("""
            SELECT ulh."userId", ulh."lockerId", ulh."createdAt"
            FROM "User_Locker_History" ulh
            JOIN "Subscription" s ON s."userId" = ulh."userId"
            WHERE s.active = TRUE AND s."paymentConfirmed" = TRUE
              AND ulh."lockerAction" IN ('OPEN', 'CLOSE')
            ORDER BY ulh."userId", ulh."createdAt"
        """)
        rows = cursor.fetchall()

        # Step 3: Group locker history by user
        user_sequences = defaultdict(list)
        for user_id, locker_id, _ in rows:
            user_sequences[user_id].append(locker_id)

        # Step 4: Check for achievement condition (same locker used 10 times in a row)
        for user_id, sequence in user_sequences.items():
            count = 1
            for i in range(1, len(sequence)):
                if sequence[i] == sequence[i - 1]:
                    count += 1
                    if count == 10:
                        # Check if already awarded
                        cursor.execute("""
                            SELECT 1 FROM "User_Achievement"
                            WHERE "userId" = %s AND "achievementId" = %s
                        """, (user_id, achievement_id))
                        if cursor.fetchone():
                            break

                        # Award achievement
                        cursor.execute("""
                            INSERT INTO "User_Achievement" ("userId", "achievementId")
                            VALUES (%s, %s)
                        """, (user_id, achievement_id))
                        print(f"🏆 User {user_id} achieved 'True Love'!")
                        break
                else:
                    count = 1  # Reset count

        conn.commit()

    except Exception as e:
        print("❌ Error in True Love achievement processor:", e)
        conn.rollback()
    finally:
        cursor.close()
        conn.close()
