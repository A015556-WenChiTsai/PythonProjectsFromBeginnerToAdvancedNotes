import asyncio
import time
from typing import List, Generator, AsyncGenerator

class DishFactory:
    # 類別屬性：所有廚房共用的資訊
    kitchen_name = "SkhAi 超級廚房"

    def __init__(self, chef_name: str):
        # 實例屬性：每個廚房實例自己的名字
        self.chef_name = chef_name

    # 1. 實例方法 (Instance Method)
    def prepare_menu(self) -> List[str]:
        """一般列表方式：一次準備好所有菜名"""
        return ["和牛", "龍蝦", "松露"]

    # 2. 實例方法 + 產生器 (Generator)
    def stream_dishes(self) -> Generator[str, None, None]:
        """一道一道上菜，節省記憶體"""
        dishes = ["前菜", "主餐", "甜點"]
        for dish in dishes:
            yield f"[{self.chef_name}] 準備的 {dish}"

    # 3. 類別方法 (Class Method)
    @classmethod
    def create_with_default_chef(cls):
        """工廠模式：快速創建一個預設廚師的工廠"""
        print(f"\n--- 正在從 {cls.kitchen_name} 招募預設廚師 ---")
        return cls("阿基師")

    # 4. 靜態方法 (Static Method)
    @staticmethod
    def is_healthy(ingredient: str) -> bool:
        """工具函式：判斷食材是否健康 (不需要知道廚師是誰)"""
        healthy_list = ["蔬菜", "水果", "魚類"]
        return ingredient in healthy_list

    # 5. 非同步產生器 (Async Generator)
    async def async_cooking_stream(self) -> AsyncGenerator[str, None]:
        """模擬慢速烹飪過程"""
        tasks = ["慢火燉牛肉", "低溫熟成魚排"]
        for task in tasks:
            await asyncio.sleep(1) # 模擬等待時間
            yield task

# ==========================================
# 核心執行邏輯 (相容 VS Code Shift+Enter)
# ==========================================

async def main():
    # A. 測試類別方法 (工廠模式)
    factory = DishFactory.create_with_default_chef()
    
    # B. 測試靜態方法
    food = "蔬菜"
    print(f"檢查 {food} 是否健康: {DishFactory.is_healthy(food)}")

    # C. 測試同步產生器 (實例方法)
    print("\n=== 開始同步上菜 ===")
    for dish in factory.stream_dishes():
        print(f"服務生端出: {dish}")

    # D. 測試非同步產生器
    print("\n=== 開始非同步烹飪 (每道需 1 秒) ===")
    async for dish in factory.async_cooking_stream():
        print(f"廚房廣播: {dish} 完成！")

if __name__ == "__main__":
    try:
        # 嘗試直接運行 (適用於終端機執行 python檔)
        asyncio.run(main())
    except RuntimeError:
        # 處理 VS Code 互動視窗 (Shift+Enter) 已有 Event Loop 的情況
        import nest_asyncio
        # 如果你的環境沒裝 nest_asyncio，可以用以下簡單方案：
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # 在 Jupyter/VS Code 互動環境中，直接建立 Task
            task = loop.create_task(main())
            print("[系統提示] 已在背景建立非同步任務，請查看下方輸出...")
        else:
            loop.run_until_complete(main())