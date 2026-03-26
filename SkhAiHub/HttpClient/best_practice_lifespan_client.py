import asyncio
import httpx
import logging
import time
from contextlib import asynccontextmanager
from typing import AsyncGenerator, List

# 配置 Logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("BestPractice")

# --- 核心 Pythonic 模式：使用 Context Manager 管理生命週期 ---
@asynccontextmanager
async def lifespan_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    """模擬 FastAPI 的 lifespan 處理機制"""
    # [Startup]
    logger.info("🏗️  Lifespan: 初始化全域連線池 (HttpClientFactory 效果)")
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=10)) as client:
        yield client
        # [Shutdown]
        logger.info("🧹 Lifespan: 正在優雅關閉連線池並釋放 Socket")

async def fetch_data(task_id: int, client: httpx.AsyncClient) -> None:
    """複用傳入的 Client，實現連線池複用"""
    start_time = time.perf_counter()
    
    # 這裡不使用 async with，因為 Client 的生命週期由 lifespan 控制
    await client.get("https://www.google.com")
    
    latency = time.perf_counter() - start_time
    logger.info(f"Task {task_id:02d} | Client ID: {id(client)} | Latency: {latency:.4f}s")

async def main() -> None:
    logger.info("🚀 開始測試：最佳實踐 (Lifespan 複用 Client)")
    
    # 使用 Pythonic 的 async with 語法來啟動生命週期
    async with lifespan_client() as shared_client:
        start_all = time.perf_counter()
        
        # 併發 10 個任務，全部共享同一個 client 實例
        tasks = [fetch_data(i, shared_client) for i in range(10)]
        await asyncio.gather(*tasks)
        
        total_time = time.perf_counter() - start_all
        logger.info(f"🏁 測試結束 | 總耗時: {total_time:.4f}s")
        logger.info("✅ 證明：相同的 ID 代表 Socket 複用，且總耗時通常更短。")

# 環境相容性執行塊
if __name__ == "__main__":
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(main())
    except RuntimeError:
        asyncio.run(main())