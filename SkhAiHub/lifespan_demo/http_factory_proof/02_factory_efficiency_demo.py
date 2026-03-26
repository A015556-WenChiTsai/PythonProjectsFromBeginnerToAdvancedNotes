# http_factory_proof/02_factory_efficiency_demo.py
import asyncio
import time
from contextlib import asynccontextmanager

class ManagedHttpClient:
    """模擬 C# AddHttpClient 的底層 Handler 管理"""
    def __init__(self, base_url, timeout):
        self.base_url = base_url
        self.timeout = timeout
        self.created_at = time.time()
        self.handler_id = "POOL_HANDLER_001"
        print(f"【開發效率】已套用全域配置: BaseUrl={base_url}, Timeout={timeout}s")

    async def get(self, path):
        # 模擬 DNS 檢查：如果 Handler 超過 4 秒就強制刷新 (模擬 SetHandlerLifetime)
        if time.time() - self.created_at > 4:
            print(f"\n【DNS 更新】偵測到 Handler 過期，正在更換底層連線以刷新 DNS...")
            self.handler_id = "POOL_HANDLER_NEW_999"
            self.created_at = time.time()
        
        return f"使用 [{self.handler_id}] 存取 {self.base_url}{path}"

# 模擬 FastAPI 的 app.state
class AppState:
    http_client = None

@asynccontextmanager
async def lifespan():
    # 相當於 HTTPClientManager.startup()
    print("--- [啟動區] 初始化 HttpClientFactory ---")
    AppState.http_client = ManagedHttpClient("https://api.skh.org", timeout=30)
    yield
    # 相當於 HTTPClientManager.shutdown()
    print("\n--- [關閉區] 釋放連線池 ---")
    AppState.http_client = None

async def run_test():
    async with lifespan():
        print("\n特性證明：3. DNS 更新 (自動汰換) | 4. 開發效率 (集中配置)")
        
        for i in range(1, 7):
            # 模擬每秒一個請求
            result = await AppState.http_client.get("/v1/user")
            print(f"[請求 {i:02d}] {result}")
            await asyncio.sleep(1)

    print("\n[結果總結]")
    print("1. 連線管理：所有請求共用同一個 Handler ID，直到過期。")
    print("2. DNS 更新：當時間超過 4 秒，系統自動更換 Handler，確保 IP 變更時能抓到新的。")
    print("3. 開發效率：開發者只需呼叫 .get('/path')，不需重複寫 BaseUrl 或 Timeout。")

if __name__ == "__main__":
    try:
        asyncio.run(run_test())
    except RuntimeError:
        asyncio.create_task(run_test())