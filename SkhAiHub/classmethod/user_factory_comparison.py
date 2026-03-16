import asyncio

class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def __repr__(self):
        return f"【使用者: {self.name}, 年齡: {self.age}】"

    # --- 這是你的救星：工廠方法 ---

    @classmethod
    def from_api(cls, data):
        """專門處理字典格式"""
        # cls 就是 User 類別本身
        return cls(data["name"], data["age"])

    @classmethod
    def from_old_system(cls, data_str):
        """專門處理 '姓名-年齡' 這種字串"""
        name, age = data_str.split("-")
        # 這裡可以集中處理邏輯，例如：檢查年齡是否為數字
        return cls(name, int(age))

    # 結合你之前的非同步產生器練習
    async def load_data_effect(self):
        print(f"正在從資料庫讀取 {self.name} 的詳細資料...")
        for i in range(1, 4):
            await asyncio.sleep(0.3)
            yield f"資料區塊 {i} 已載入"

# ==========================================
# 執行邏輯 (VS Code Shift+Enter 相容)
# ==========================================

async def main():
    print("=== 使用 @classmethod 的優雅寫法 ===")
    
    # 1. 處理 API 資料
    api_data = {"name": "小明", "age": 20}
    u1 = User.from_api(api_data) # 一行搞定，不用在外面拆解
    print(f"API 建立成功: {u1}")

    # 2. 處理字串資料
    u2 = User.from_old_system("小紅-25") # 一行搞定，邏輯藏在裡面
    print(f"字串建立成功: {u2}")

    print("\n--- 執行非同步任務 ---")
    async for status in u2.load_data_effect():
        print(status)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError:
        import asyncio
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(main())
        else:
            loop.run_until_complete(main())