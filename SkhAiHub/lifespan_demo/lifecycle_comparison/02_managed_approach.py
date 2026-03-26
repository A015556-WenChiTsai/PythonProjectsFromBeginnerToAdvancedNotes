# lifecycle_comparison/02_managed_approach.py
import asyncio
import time
import uuid
from contextlib import asynccontextmanager

# 模擬你的 HTTPClientManager 或 RedisClientService
class ManagedResourceManager:
    _instance = None

    def __init__(self):
        self.pool_id = uuid.uuid4().hex[:8]
        self.is_ready = False

    async def startup(self):
        print(f"【啟動區】正在初始化資源池 {self.pool_id} (建立長連線)...")
        await asyncio.sleep(1) # 模擬一次性的初始化耗時
        self.is_ready = True
        print("【啟動區】資源池已就緒。")

    async def shutdown(self):
        print(f"【關閉區】正在釋放資源池 {self.pool_id}...")
        await asyncio.sleep(0.5)
        self.is_ready = False

    async def get_data(self):
        if not self.is_ready:
            raise RuntimeError("資源尚未啟動！")
        # 使用池中已有的連線，速度極快
        await asyncio.sleep(0.01) 
        return f"[Request] 使用池化資源 {self.pool_id} 完成"

# 全域單例
resource_manager = ManagedResourceManager()

@asynccontextmanager
async def lifespan():
    # 1. 啟動區：對應 HTTPClientManager.startup()
    await resource_manager.startup()
    try:
        yield
    finally:
        # 2. 關閉區：對應 HTTPClientManager.shutdown()
        await resource_manager.shutdown()

async def handle_request(request_id):
    # ✅ 正確示範：從全域已啟動的管理器獲取資源
    result = await resource_manager.get_data()
    print(f"請求 {request_id}: {result}")

async def main():
    print("=== 執行 [Managed] 模式 (有啟動區管理) ===")
    start_time = time.perf_counter()

    # 模擬 FastAPI 的 lifespan 生命週期
    async with lifespan():
        # 模擬 5 個併發請求
        tasks = [handle_request(i) for i in range(5)]
        await asyncio.gather(*tasks)

    end_time = time.perf_counter()
    print(f"--- 總耗時: {end_time - start_time:.2f} 秒 (含啟動與關閉) ---")
    print("結論：所有請求共用同一個資源池 ID，執行速度快且節省系統資源。")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as e:
        if "running event loop" in str(e):
            asyncio.create_task(main())
        else:
            raise e