import logging

# 設定日誌，只看重點
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger("RobotDemo")

class Robot:
    def __init__(self, name):
        self.name = name  # 這是「這台」機器人的名字

    # ==========================================
    # 1. 一般方法 (Instance Method) -> 需要 self
    # ==========================================
    def say_hi(self):
        # 必須要有「這台」機器人，才能叫出「它的」名字
        logger.info(f"🤖 [一般方法] 我是機器人，我的名字叫: {self.name}")

    # ==========================================
    # 2. 類別方法 (@classmethod) -> 需要 cls
    # ==========================================
    @classmethod
    def create_anonymous(cls):
        # 這裡還沒有機器人，我們正要「生產」一台
        logger.info("工廠正在生產一台『無名』機器人...")
        return cls(name="無名氏") # 等同於呼叫 Robot(name="無名氏")

    # ==========================================
    # 3. 錯誤示範：該用沒用 (沒加 @classmethod)
    # ==========================================
    def wrong_factory(name):
        return Robot(name)

    # ==========================================
    # 4. 錯誤示範：不該用卻用 (在 @classmethod 裡找 self)
    # ==========================================
    @classmethod
    def wrong_say_hi(cls):
        # ❌ 慘劇：cls 是「工廠/模具」，它沒有名字！
        return f"我的名字是 {cls.name}" 

# --- 執行測試 ---

# ✅ 正確用法 A：先有實例，再叫它說話
bot1 = Robot("小乖")
bot1.say_hi() 

# ✅ 正確用法 B：直接叫「類別」幫我生一個機器人 (工廠模式)
bot2 = Robot.create_anonymous()
bot2.say_hi()

print("-" * 30)

# ❌ 錯誤 C：沒加 @classmethod 卻想叫類別做事
try:
    # 在 C# 這樣寫可以(static)，但在 Python 沒加裝飾器，這行會變得很尷尬
    Robot.wrong_factory("小黑") 
    logger.info("⚠️  C 情境：在 Python 3 雖然勉強能跑，但這不是標準寫法，會讓同事困惑。")
except Exception as e:
    logger.error(f"❌ C 報錯了: {e}")

# ❌ 錯誤 D：在 @classmethod 裡存取實例變數
try:
    Robot.wrong_say_hi()
except AttributeError as e:
    logger.error(f"❌ D 報錯了：工廠(cls) 根本不知道名字是什麼！錯誤訊息: {e}")