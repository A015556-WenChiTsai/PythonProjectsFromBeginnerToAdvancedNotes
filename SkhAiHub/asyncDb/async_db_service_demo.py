import asyncio
import logging
import sys

# --- 1. 設定日誌系統 (同時輸出到螢幕與檔案) ---
logger = logging.getLogger("DB_Demo")
logger.setLevel(logging.DEBUG)

# 輸出到檔案
file_handler = logging.FileHandler("debug_log.txt", mode="w", encoding="utf-8")
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(file_handler)

# 輸出到螢幕
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
logger.addHandler(console_handler)

# --- 2. 模擬 SQLAlchemy 的行為 (為了讓你直接執行) ---
class MockResult:
    def scalars(self):
        return self
    def all(self):
        return ["蘋果", "香蕉", "橘子"]

class MockAsyncSession:
    async def execute(self, query):
        logger.debug(f"[變數追蹤] 執行 SQL 查詢語句: {query}")
        await asyncio.sleep(0.8)  # 模擬資料庫讀取時間
        return MockResult()

    async def __aenter__(self):
        logger.info("【連線】資料庫 Session 已開啟")
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        logger.info("【中斷】資料庫 Session 已關閉")

# --- 3. 文章中的 Service 邏輯 (這就是你問的那段) ---
async def get_all_items(db: MockAsyncSession):
    """
    這就是文章中的非同步寫法
    """
    query = "SELECT * FROM items" # 模擬 select(models.Item)
    logger.debug(f"[變數追蹤] 進入 get_all_items, db instance: {id(db)}")
    
    # 關鍵點：呼叫資料庫 I/O 時必須使用 await
    result = await db.execute(query) 
    
    # 取得結果 (通常 scalars().all() 是同步的，因為資料已經被 await 拿回來了)
    items = result.scalars().all()
    
    logger.debug(f"[變數追蹤] 查詢結果 items: {items}")
    return items

# --- 4. 測試主程式 ---
async def main():
    logger.info("--- 開始執行非同步資料庫查詢範例 ---")
    
    # 使用 async with 管理 Session
    async with MockAsyncSession() as db:
        items = await get_all_items(db)
        print(f"\n最終拿到的資料是: {items}\n")
        
    logger.info("--- 範例執行結束 ---")

# --- 5. VS Code Shift+Enter 相容性執行邏輯 ---
if __name__ == "__main__":
    try:
        # 檢查是否已經有運行的 Event Loop (VS Code 互動視窗環境)
        loop = asyncio.get_running_loop()
        if loop.is_running():
            logger.info("偵測到 VS Code 互動環境，使用 create_task 執行...")
            loop.create_task(main())
    except RuntimeError:
        # 正常終端機執行環境
        asyncio.run(main())