from achievement.true_love import award_true_love_achievement
from achievement.divide_loncker import award_divide_and_loncker_achievement
from achievement.vini_vidi_locavi import award_vini_vidi_locavi_achievement
from achievement.a_real_lockal import award_real_lockal_achievement
from achievement.lockaholic import award_lockaholic_achievement


def generate_user_achievements():
    print("🏁 Starting daily achievement scan...")

    try:
        award_true_love_achievement()
        award_divide_and_loncker_achievement()
        award_vini_vidi_locavi_achievement()
        award_real_lockal_achievement()
        award_lockaholic_achievement()

    except Exception as e:
        print(f"🔴 Critical error in achievement processing: {str(e)}")
        # 这里可以添加邮件/短信报警逻辑
        # send_alert_notification(e)

    finally:
        print("✅ Achievement scan completed.")


if __name__ == "__main__":
    generate_user_achievements()