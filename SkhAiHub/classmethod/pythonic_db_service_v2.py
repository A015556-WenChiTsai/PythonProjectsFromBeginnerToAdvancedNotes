import asyncio
import logging
import sys

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger("DB_Demo")

class MockAsyncSession:
    async def execute(self, query): return None
    async def __aenter__(self): return self
    async def __aexit__(self, *args): pass

class ItemService:
    def __init__(self, service_name: str):
        self.service_name = service_name

    # --- 情境 A: 正確的一般方法 ---
    async def get_all_items(self, db):
        logger.info(f"✅ [正確] 正在使用實例 '{self.service_name}' 查詢")
        return ["蘋果"]

    # --- 情境 B: 正確的類別方法 ---
    @classmethod
    def create_default(cls):
        logger.info(f"✅ [正確] 使用類別 {cls.__name__} 建立實例")
        return cls(service_name="預設服務")

    # --- 情境 C: 錯誤 (沒加裝飾器) ---
    def wrong_no_decorator(name):
        return ItemService(name)

    # --- 情境 D: 錯誤 (誤用 @classmethod) ---
    @classmethod
    def wrong_use_classmethod(cls):
        # 嘗試存取只有實例才有的資料
        return cls.service_name 

async def main():
    # --- 測試 A & B ---
    logger.info("=== 開始測試 A & B (正確用法) ===")
    service = ItemService.create_default()
    async with MockAsyncSession() as db:
        await service.get_all_items(db)

    print("-" * 30)

    # --- 測試 C ---
    logger.info("=== 開始測試 C (沒加裝飾器的隱患) ===")
    # 1. 用類別呼叫 (在 Python 3 竟然會過，這就是陷阱)
    temp = ItemService.wrong_no_decorator("Test")
    logger.warning("⚠️  警告：用類別呼叫沒加裝飾器的方法，雖然會過，但這是不良實踐。")
    
    # 2. 用實例呼叫 (這就會噴錯了！)
    try:
        service.wrong_no_decorator("NewName")
    except TypeError as e:
        logger.error(f"❌ [情境 C 慘劇] 用實例呼叫時崩潰了！錯誤：{e}")

    print("-" * 30)

    # --- 測試 D ---
    logger.info("=== 開始測試 D (誤用 @classmethod) ===")
    try:
        ItemService.wrong_use_classmethod()
    except AttributeError as e:
        logger.error(f"❌ [情境 D 慘劇] 類別拿不到實例變數！錯誤：{e}")

    print("\n" + "="*30)
    logger.info("🏁 所有測試執行完畢，程式正常結束。")
    print("="*30)

if __name__ == "__main__":
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(main())
    except RuntimeError:
        asyncio.run(main())