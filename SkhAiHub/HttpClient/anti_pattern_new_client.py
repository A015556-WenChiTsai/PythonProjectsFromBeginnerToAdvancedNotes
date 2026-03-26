import asyncio
import httpx
import logging
import time
from typing import List

# 配置 Logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("AntiPattern")

async def fetch_data(task_id: int) -> None:
    """模擬一個 Request 處理函式，每次都錯誤地建立新 Client"""
    start_time = time.perf_counter()
    
    # Pythonic 的資源管理，但在此場景是誤用，因為它頻繁開啟/關閉 Socket
    async with httpx.AsyncClient() as client:
        client_id = id(client)
        await client.get("https://www.google.com")
        latency = time.perf_counter() - start_time
        logger.info(f"Task {task_id:02d} | Client ID: {client_id} | Latency: {latency:.4f}s")

async def main() -> None:
    logger.info("🚀 開始測試：反模式 (每次請求建立新 Client)")
    
    # Pythonic: 使用列表推導式建立併發任務
    tasks: List[asyncio.Task] = [fetch_data(i) for i in range(10)]
    
    start_all = time.perf_counter()
    await asyncio.gather(*tasks)
    
    total_time = time.perf_counter() - start_all
    logger.info(f"🏁 測試結束 | 總耗時: {total_time:.4f}s")
    logger.warning("❌ 證明：10 個不同的 ID 代表 10 組 Socket 資源被浪費。")

# 環境相容性執行塊
if __name__ == "__main__":
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(main())
    except RuntimeError:
        asyncio.run(main())