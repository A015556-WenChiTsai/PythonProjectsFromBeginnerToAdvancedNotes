import asyncio
import time
import uuid

# 模擬你的 HTTPClientManager
class HTTPClientManager:
    _handler_id = None
    
    @classmethod
    def startup(cls):
        cls._handler_id = str(uuid.uuid4())[:8]
        print(f">>> [建立] 產生新的底層 Handler (ID: {cls._handler_id})")

    @classmethod
    def get_client(cls):
        # 模擬 C# 的 HttpClient client = new HttpClient()
        # 但底層共用同一個 Handler ID
        client_hash = hash(time.time()) % 100000000
        print(f"    >>> [使用] 底層 Handler ID: {cls._handler_id} | HttpClient Hash: {client_hash}")
        return cls._handler_id

    @classmethod
    async def shutdown(cls):
        print(f"\n<<< [銷毀] Handler (ID: {cls._handler_id}) 釋放資源")

async def main():
    print("=== 執行：指令式管理 (無法自動處理 4 秒刷新) ===")
    
    # 1. 啟動區 (手動)
    HTTPClientManager.startup()
    
    try:
        for i in range(1, 11):
            print(f"[請求 {i:02d}]", end=" ")
            HTTPClientManager.get_client()
            await asyncio.sleep(1) # 模擬每秒執行一次
            
            if i == 5:
                print("--- (此時 C# 的 Handler 應該要過期了，但手動模式下它還在) ---")
    finally:
        # 2. 關閉區 (手動)
        await HTTPClientManager.shutdown()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as e:
        if "running event loop" in str(e):
            asyncio.create_task(main())