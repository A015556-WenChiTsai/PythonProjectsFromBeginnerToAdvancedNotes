# lifecycle_comparison/01_naive_approach.py
import asyncio
import time
import uuid

class NaiveHttpClient:
    def __init__(self):
        self.id = uuid.uuid4().hex[:8]
        
    async def send_request(self):
        # 模擬 TCP 握手與 SSL 協商的耗時
        await asyncio.sleep(0.5) 
        return f"[Request] 使用連線 {self.id} 完成"

async def handle_request(request_id):
    # ❌ 錯誤示範：每次請求都實例化一個新的客戶端
    # 這就像在 C# 迴圈裡寫 new HttpClient()
    client = NaiveHttpClient()
    result = await client.send_request()
    print(f"請求 {request_id}: {result}")

async def main():
    print("=== 執行 [Naive] 模式 (無啟動區管理) ===")
    start_time = time.perf_counter()
    
    # 模擬 5 個併發請求
    tasks = [handle_request(i) for i in range(5)]
    await asyncio.gather(*tasks)
    
    end_time = time.perf_counter()
    print(f"--- 總耗時: {end_time - start_time:.2f} 秒 ---")
    print("結論：每個請求都產生新的連線 ID，且耗時極長，容易造成資源耗盡。")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as e:
        if "running event loop" in str(e):
            asyncio.create_task(main())
        else:
            raise e