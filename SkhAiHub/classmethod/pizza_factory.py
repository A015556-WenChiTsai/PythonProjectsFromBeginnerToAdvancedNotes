import asyncio

class Pizza:
    def __init__(self, ingredients: list):
        """這是標準初始化：你必須手動給配料清單"""
        self.ingredients = ingredients

    def __repr__(self):
        return f"披薩 (配料: {', '.join(self.ingredients)})"

    # --- 這裡就是 @classmethod 的威力 ---
    
    @classmethod
    def margherita(cls):
        """菜單 1 號：瑪格麗特。不需要客人輸入配料，我們幫他配好。"""
        print(">> 收到瑪格麗特訂單，自動配料：起司、番茄")
        # cls(...) 等於呼叫 Pizza(...)
        return cls(["起司", "番茄"])

    @classmethod
    def meat_lover(cls):
        """菜單 2 號：肉食主義。"""
        print(">> 收到肉食主義訂單，自動配料：臘腸、培根、火腿")
        return cls(["臘腸", "培根", "火腿"])

    # --- 結合你學過的非同步產生器 ---
    async def cook_step_by_step(self):
        """模擬烤披薩的過程"""
        print(f"開始製作: {self}")
        for ingredient in self.ingredients:
            await asyncio.sleep(0.5)
            yield f"正在鋪上... {ingredient}"
        print("✅ 披薩出爐！")

# ==========================================
# 執行邏輯 (VS Code Shift+Enter 相容)
# ==========================================

async def main():
    print("--- 情況 A: 使用一般 __init__ (很麻煩，要自己記配料) ---")
    custom_pizza = Pizza(["鳳梨", "火腿"]) # 夏威夷披薩
    print(f"客人自訂了: {custom_pizza}")

    print("\n--- 情況 B: 使用 @classmethod (像點菜單一樣簡單) ---")
    # 注意：我們直接用 Pizza.margherita()，不需要先建立一個 Pizza 物件
    m_pizza = Pizza.margherita()
    
    print("\n--- 開始非同步烹飪 ---")
    async for process in m_pizza.cook_step_by_step():
        print(process)

if __name__ == "__main__":
    try:
        # 正常執行
        asyncio.run(main())
    except RuntimeError:
        # VS Code Shift+Enter 專用
        import asyncio
        loop = asyncio.get_event_loop()
        loop.create_task(main())