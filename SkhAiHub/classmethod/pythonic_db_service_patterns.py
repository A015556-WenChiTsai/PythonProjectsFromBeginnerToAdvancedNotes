import asyncio
import logging
import sys

# --- 1. 日誌設定 ---
logging.basicConfig(
    level=logging.DEBUG,
    format='%(levelname)s: %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("ClassMethodDemo")

# --- 2. 模擬資料庫組件 (保持不變) ---
class MockResult:
    def scalars(self): return self
    def all(self): return ["蘋果", "香蕉", "橘子"]

class MockAsyncSession:
    async def execute(self, query):
        await asyncio.sleep(0.5)
        return MockResult()
    async def __aenter__(self): return self
    async def __aexit__(self, *args): pass

# --- 3. 核心展示：ItemService 類別 ---
class ItemService:
    def __init__(self, service_name: str):
        # 這是實例變數 (Instance Variable)
        # 每一台「服務機台」可以有不同的名字
        self.service_name = service_name

    # ==========================================
    # 情境 A: 【正確】使用一般方法 (Instance Method)
    # 原因：我們需要用到 self.service_name (這台機器的名字)
    # ==========================================
    async def get_all_items(self, db: MockAsyncSession):
        logger.info(f"[{self.service_name}] 正在執行查詢...")
        query = "SELECT * FROM items"
        result = await db.execute(query)
        return result.scalars().all()

    # ==========================================
    # 情境 B: 【正確】使用 @classmethod (工廠模式)
    # 原因：我們還沒有實例，這個方法是用來「生產」出一個預設的 Service
    # ==========================================
    @classmethod
    def create_default_service(cls):
        logger.info(f"使用類別 {cls.__name__} 建立預設服務...")
        # cls 就是 ItemService 本身，這行等於 return ItemService("Default-Service")
        return cls(service_name="Default-Service")

    # ==========================================
    # 情境 C: 【錯誤】該用 @classmethod 卻沒用
    # 後果：你必須先「手動生出一台機器」才能呼叫這個「生產機器的方法」，邏輯不通。
    # ==========================================
    def wrong_factory_no_decorator(service_name):
        # 這裡沒加 @classmethod，也沒傳 self
        return ItemService(service_name)

    # ==========================================
    # 情境 D: 【錯誤】不該用 @classmethod 卻用了
    # 後果：你會拿不到 self.service_name，程式會噴錯。
    # ==========================================
    @classmethod
    async def wrong_use_of_classmethod(cls, db: MockAsyncSession):
        # 慘劇：你想印出 service_name，但 cls 是「模具」，模具沒有名字，只有「成品」才有名字
        try:
            logger.info(f"[{cls.service_name}] 嘗試執行...") # 這行會報錯
        except AttributeError as e:
            logger.error(f"❌ 錯誤發生：類別(cls) 拿不到實例變數! 錯誤訊息: {e}")

# --- 4. 測試主程式 ---
async def main():
    logger.info("=== 1. 測試【正確】的用法 ===")
    # 用工廠方法生出一個實例 (Class Method)
    service = ItemService.create_default_service()
    
    async with MockAsyncSession() as db:
        # 用實例執行查詢 (Instance Method)
        items = await service.get_all_items(db)
        logger.info(f"查詢成功: {items}")

    print("\n" + "="*50 + "\n")

    logger.info("=== 2. 測試【錯誤】的情境 C (沒加 decorator) ===")
    try:
        # 在 C# 你可以 ItemService.StaticMethod()，但在 Python 沒加裝飾器會被當成一般方法
        # 這裡會報錯，因為 Python 期待你傳入一個 self
        ItemService.wrong_factory_no_decorator("Error-Service")
    except TypeError as e:
        logger.error(f"❌ 錯誤發生：沒加 @classmethod，Python 不讓你直接從類別呼叫! \n訊息: {e}")

    print("\n" + "="*50 + "\n")

    logger.info("=== 3. 測試【錯誤】的情境 D (誤用 @classmethod) ===")
    async with MockAsyncSession() as db:
        # 雖然是用類別呼叫，但方法內部試圖存取實例資料，會失敗
        await ItemService.wrong_use_of_classmethod(db)

# --- 5. VS Code 相容性執行邏輯 ---
if __name__ == "__main__":
    try:
        loop = asyncio.get_running_loop()
        if loop.is_running():
            loop.create_task(main())
    except RuntimeError:
        asyncio.run(main())