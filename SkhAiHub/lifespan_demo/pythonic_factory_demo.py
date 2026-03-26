import asyncio
import time
import uuid
from contextlib import asynccontextmanager

class SmartHttpClientFactory:
    def __init__(self, lifetime=4):
        self.lifetime = lifetime
        self.current_handler_id = None
        self.created_at = 0

    @asynccontextmanager
    async def get_client(self):
        # 精髓：自動檢查生命週期 (類似 C# Handler Lifetime)
        now = time.time()
        
        # 如果 Handler 不存在或已過期 (4秒)
        if not self.current_handler_id or (now - self.created_at) > self.lifetime:
            if self.current_handler_id:
                print(f"\n<<< [過期銷毀] Handler (ID: {self.current_handler_id})")
            
            self.current_handler_id = str(uuid.uuid4())[:8]
            self.created_at = now
            print(f"\n>>> [自動建立] 產生新的 HttpMessageHandler (ID: {self.current_handler_id})")

        # 模擬 HttpClient 實例 (每次都是新的 Hash)
        client_hash = hash(uuid.uuid4()) % 100000000
        print(f"    >>> [使用] 底層 Handler ID: {self.current_handler_id} | HttpClient Hash: {client_hash}")
        
        yield self.current_handler_id

async def main():
    print("=== 執行：Pythonic 工廠管理 (證明 4 秒自動刷新) ===")
    
    # 在 Python 中，我們不需要在啟動區手動 startup()
    # 資源的管理被封裝在 factory 內部
    factory = SmartHttpClientFactory(lifetime=4)

    for i in range(1, 11):
        print(f"[請求 {i:02d}]", end="")
        async with factory.get_client() as client:
            # 模擬執行請求
            await asyncio.sleep(1) 

    print("\n--- 測試結束 ---")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as e:
        if "running event loop" in str(e):
            asyncio.create_task(main())