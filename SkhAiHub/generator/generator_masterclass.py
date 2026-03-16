import asyncio
import time

# ==========================================
# 1. 同步範例：傳統列表 vs 產生器 (Generator)
# ==========================================

def serve_all_dishes():
    """一次性端上所有菜 (List 方式)"""
    print("\n[餐廳] 廚房一次準備好所有菜...")
    dishes = ["牛肉", "羊肉", "蔬菜", "火鍋料", "海鮮"]
    # 缺點：如果菜有 1 萬道，桌子（記憶體）會放不下
    return dishes

def serve_dishes_gradually():
    """一道一道上菜 (Generator 方式)"""
    print("\n[餐廳] 廚房準備好母雞，隨時可以下蛋/上菜...")
    yield "牛肉"      # 程式停在這裡，直到客人要吃下一道
    yield "羊肉"
    yield "蔬菜"
    yield "火鍋料"
    yield "海鮮"

# ==========================================
# 2. 非同步範例：讓程式在等待時不卡住
# ==========================================

async def count_to_three_async():
    """非同步產生器：每隔一秒產生一個數字"""
    for i in range(1, 4):
        await asyncio.sleep(1)  # 模擬非同步 IO (例如從網路抓資料)
        yield i

# ==========================================
# 3. 核心執行邏輯 (Pythonic 寫法)
# ==========================================

async def main():
    print("=== 1. 同步測試：一次性上菜 ===")
    dishes = serve_all_dishes()
    for dish in dishes:
        print(f"吃掉: {dish}")

    print("\n=== 2. 同步測試：一道一道上 (Generator) ===")
    # 這裡不會立刻執行函數內容，而是得到一個產生器物件
    waiter = serve_dishes_gradually() 
    print(f"取得產生器物件: {waiter}")
    
    # 只有在 loop 時，才會真正執行 yield 之前的程式碼
    for dish in waiter:
        print(f"慢慢品嚐: {dish}")

    print("\n=== 3. 非同步測試：async for ===")
    print("開始計時 (每秒產生一個)...")
    # 注意：非同步產生器必須使用 'async for'
    async for num in count_to_three_async():
        print(f"非同步取得數字: {num}")

    print("\n--- 所有範例執行完畢 ---")

# ==========================================
# 4. VS Code Shift+Enter 相容性處理
# ==========================================
if __name__ == "__main__":
    try:
        # 正常執行 (python generator_masterclass.py)
        asyncio.run(main())
    except RuntimeError:
        # VS Code 互動視窗 (Shift+Enter) 專用處理
        # 因為互動視窗已經有一個正在運行的 Event Loop
        print("\n[系統提示] 偵測到互動式環境，切換執行模式...\n")
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # 在現有的 loop 中建立任務
            loop.create_task(main())
        else:
            loop.run_until_complete(main())