import asyncio
from contextlib import asynccontextmanager

@asynccontextmanager
async def get_api_session(url: str):
    """
    這是最 Pythonic 的做法：
    利用 Generator 處理邏輯，利用裝飾器對接協議。
    """
    # --- Setup (相當於 __aenter__) ---
    print(f"【連線】開啟 {url}")
    await asyncio.sleep(1)
    session = f"SID_{url.split('.')[-2].upper()}"
    
    try:
        yield session # 將控制權交給 async with 區塊
    finally:
        # --- Teardown (相當於 __aexit__) ---
        # 使用 finally 確保即便 async with 內部噴錯，這裡也一定會執行
        print(f"【中斷】關閉 {url}")
        await asyncio.sleep(0.5)

async def main():
    # 這種寫法優雅、安全、易讀
    async with get_api_session("https://api.google.com") as session:
        print(f"【執行】使用 {session} 中...")
        await asyncio.sleep(0.5)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError:
        # 完美相容 VS Code Shift+Enter
        import nest_asyncio
        nest_asyncio.apply() # 這是處理 VS Code 互動視窗最專業的做法
        asyncio.create_task(main())