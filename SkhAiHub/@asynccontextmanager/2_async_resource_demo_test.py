import asyncio
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# --- 模擬一個資料庫類別 ---
class MockDatabase:
    async def connect(self):
        logger.info("[DB] 正在建立連線...")
        await asyncio.sleep(1)
        logger.info("[DB] 連線已建立。")

    async def disconnect(self):
        logger.info("[DB] 正在關閉連線...")
        await asyncio.sleep(0.5)
        logger.info("[DB] 連線已安全關閉。")

    async def fetch_data(self):
        logger.info("[DB] 正在查詢數據...")
        await asyncio.sleep(0.5)
        return {"id": 1, "name": "Pythonic Code"}

async def main():
    logger.info("=== 程式開始執行 ===")
    
    # 執行方案 A
    # await manual_approach()
    db = MockDatabase()
    try:
        await db.connect()
        data = await db.fetch_data()
        logger.info(f"[業務邏輯] 取得資料: {data}")
    except Exception as e:
        logger.error(f"[錯誤] 發生問題: {e}")
    finally:
        # 你必須記得寫這段，否則連線會洩漏
        await db.disconnect()       
    # 執行方案 B
    # await pythonic_approach()
    
    logger.info("=== 程式執行完畢 ===")
if __name__ == "__main__":
    # 這是你要求的特殊啟動區塊，相容於 Jupyter/VS Code Interactive
    try:
        loop = asyncio.get_running_loop()
        if loop.is_running():
            logger.info("偵測到運行中的 Event Loop，使用 create_task 執行...")
            loop.create_task(main())
    except RuntimeError:
        # 如果沒有運行中的 loop，則使用標準的 asyncio.run
        logger.info("建立新的 Event Loop 執行...")
        asyncio.run(main())