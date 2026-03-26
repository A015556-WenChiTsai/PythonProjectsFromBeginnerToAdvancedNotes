# http_factory_proof/01_naive_risk_demo.py
import asyncio
import time
import uuid

# 模擬作業系統層級的 Socket 資源
class OS_Socket_Pool:
    active_sockets = 0

class NaiveClient:
    """模擬 C# 的 new HttpClient()"""
    def __init__(self):
        self.client_id = uuid.uuid4().hex[:6]
        # 每次實例化都佔用一個系統 Socket
        OS_Socket_Pool.active_sockets += 1
        
    async def request(self):
        # 模擬網路延遲
        await asyncio.sleep(0.1)
        return f"Client[{self.client_id}] 請求成功"

    def __del__(self):
        # 雖然 Python 有 GC，但 Socket 釋放通常有延遲 (TIME_WAIT)
        OS_Socket_Pool.active_sockets -= 1

async def run_test():
    print("--- [測試開始] 模擬傳統 new HttpClient() 模式 ---")
    print(f"特性證明：1. 連線管理 (每次新建) | 2. 系統風險 (Socket 耗盡)")
    
    start_time = time.perf_counter()
    
    # 模擬高併發：同時發出 50 個請求
    async def task(i):
        client = NaiveClient() # ❌ 每次都 new
        res = await client.request()
        if i % 10 == 0:
            print(f"  > 執行中... 當前系統佔用 Sockets: {OS_Socket_Pool.active_sockets}")

    await asyncio.gather(*(task(i) for i in range(50)))
    
    end_time = time.perf_counter()
    print(f"\n[結果總結]")
    print(f"- 總耗時: {end_time - start_time:.4f} 秒")
    print(f"- 最終 Socket 殘留 (模擬 TIME_WAIT): {OS_Socket_Pool.active_sockets}")
    print("-" * 50)
    print("結論：在高併發下，Socket 數量會瞬間飆升，這就是 C# 中 Socket Exhaustion 的主因。")

if __name__ == "__main__":
    try:
        asyncio.run(run_test())
    except RuntimeError:
        asyncio.create_task(run_test())