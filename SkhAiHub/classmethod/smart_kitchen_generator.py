import asyncio

class SmartKitchen:
    # 類別變數：所有廚房共用的資訊
    brand_name = "SkhAiHub 智慧廚房"

    def __init__(self, chef_name, menu):
        self.chef_name = chef_name
        self.menu = menu

    # --- 為什麼要用 @classmethod？ 範例：工廠模式 ---
    @classmethod
    def create_standard_kitchen(cls, chef_name):
        """
        這是一個工廠方法。
        使用者不需要知道標準菜單是什麼，直接呼叫此方法就能建立標準廚房。
        """
        standard_menu = ["牛肉", "羊肉", "蔬菜"]
        print(f"--- 正在初始化 {cls.brand_name} 標準配置 ---")
        return cls(chef_name, standard_menu)

    # --- 非同步產生器 (結合你之前的練習) ---
    async def serve_dishes_async(self):
        """一道一道非同步上菜"""
        print(f"主廚 {self.chef_name} 開始準備料理...")
        for dish in self.menu:
            await asyncio.sleep(0.8)  # 模擬做菜時間
            yield f"🔥 熱騰騰的 {dish}"

# ==========================================
# 核心執行邏輯 (相容 VS Code Shift+Enter)
# ==========================================

async def main():
    # 使用 classmethod 建立物件 (不需要直接呼叫 __init__)
    kitchen = SmartKitchen.create_standard_kitchen("小明")
    
    print(f"\n歡迎來到 {kitchen.brand_name}")
    print(f"今日主廚：{kitchen.chef_name}")
    print("準備上菜...\n")

    # 使用 async for 消耗產生器
    async for dish in kitchen.serve_dishes_async():
        print(f"[出菜通知] {dish}")

    print("\n--- 所有料理已上齊 ---")

if __name__ == "__main__":
    # 針對 VS Code 互動式視窗 (Jupyter/Shift+Enter) 的相容性處理
    try:
        # 嘗試在一般的終端機環境執行
        asyncio.run(main())
    except RuntimeError:
        # 如果在 VS Code 互動視窗，因為已經有 Event Loop 在跑，改用以下方式
        import nest_asyncio
        # 註：如果沒裝 nest_asyncio，在 VS Code 互動視窗通常直接 await main() 即可
        print("\n[系統提示] 偵測到互動式環境，直接執行 Task...\n")
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # 在 VS Code Shift+Enter 常用這招
            task = loop.create_task(main())
        else:
            loop.run_until_complete(main())