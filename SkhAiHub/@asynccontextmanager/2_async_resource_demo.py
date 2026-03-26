import asyncio
import logging
from contextlib import asynccontextmanager

# 設定 Logging 格式，讓你清楚看到時間與執行順序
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

# --- 方案 A: 沒有使用 @asynccontextmanager (傳統寫法) ---
async def manual_approach():
    logger.info(">>> 開始執行 [方案 A: 手動管理] <<<")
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
    logger.info(">>> [方案 A] 結束 <<<\n")

# --- 方案 B: 使用 @asynccontextmanager (Pythonic 寫法) ---
# 這相當於 C# 中實作一個回傳 IAsyncDisposable 的 Factory Method
@asynccontextmanager
async def get_db_session():
    db = MockDatabase()
    # --- 以下是 Setup (相當於 C# 構造函數或 Open) ---
    await db.connect()
    try:
        # yield 之前的代碼在進入 async with 時執行
        # yield 出去的對象就是 'as' 後面的變數
        yield db 
    finally:
        # --- 以下是 Teardown (相當於 C# 的 DisposeAsync) ---
        # 無論 yield 出去後發生什麼事，這裡保證會執行
        await db.disconnect()

async def pythonic_approach():
    logger.info(">>> 開始執行 [方案 B: @asynccontextmanager] <<<")
    
    # 使用方式極其簡潔，不需要手動寫 try...finally
    async with get_db_session() as db:
        data = await db.fetch_data()
        logger.info(f"[業務邏輯] 取得資料: {data}")
        # 這裡結束後，會自動跳回 get_db_session 執行 yield 之後的代碼
        
    logger.info(">>> [方案 B] 結束 <<<\n")

async def main():
    logger.info("=== 程式開始執行 ===")
    
    # 執行方案 A
    await manual_approach()
    
    # 執行方案 B
    await pythonic_approach()
    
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