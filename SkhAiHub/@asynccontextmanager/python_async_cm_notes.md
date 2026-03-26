這是一份為你準備的學習筆記，採用 Markdown 格式。你可以直接將其存為 `python_async_cm_notes.md`。

這份筆記特別針對 **C# 開發者** 的視角進行撰寫，幫助你快速建立知識連結。

---

# 🐍 Python 進階筆記：資源管理與實例化哲學

## 1. 為什麼 Python 不需要 `new`？

在 C# 中，`new` 是分配記憶體的關鍵字。但在 Python 中，**「類別 (Class)」本身就是一個物件**，且它是「可呼叫的 (Callable)」。

### 核心差異
*   **C#**: `var db = new MockDatabase();` (明確指令：建立新實例)
*   **Python**: `db = MockDatabase()` (呼叫類別物件：觸發 `__new__` 與 `__init__`)

### 技術總監的觀點
Python 這種設計實現了**「統一存取原則」**。對呼叫者來說，他不需要關心 `MockDatabase` 是一個類別還是一個回傳物件的工廠函數。這讓程式碼更具彈性，重構時不需要修改呼叫端的語法。

---

## 2. 什麼是 `@asynccontextmanager`？

它是 Python `contextlib` 標準庫提供的裝飾器，用來將一個 **生成器 (Generator)** 轉換為 **非同步上下文管理器 (Asynchronous Context Manager)**。

*   **C# 對應概念**：實作 `IAsyncDisposable` 介面並配合 `await using` 語法。
*   **解決問題**：自動化資源的「開啟」與「關閉」，防止資源洩漏（如資料庫連線未關閉）。

---

## 3. 程式碼對比：有他 vs 沒有他

### 方案 A：沒有使用（手動管理）
類似於 C# 中手動寫 `try { ... } finally { db.Dispose(); }`。

```python
async def manual_way():
    db = MockDatabase()
    await db.connect()
    try:
        # 業務邏輯
        await db.do_work()
    finally:
        # 必須手動確保關閉，否則會洩漏
        await db.disconnect()
```

### 方案 B：使用 `@asynccontextmanager`（Pythonic）
將資源生命週期封裝成一個可重複使用的「模板」。

```python
@asynccontextmanager
async def get_db():
    db = MockDatabase()
    await db.connect()  # Setup
    try:
        yield db        # 暫停並交出控制權 (as db)
    finally:
        await db.disconnect() # Teardown (保證執行)

# 使用時：
async with get_db() as db:
    await db.do_work()
# 離開縮排後，自動觸發 Teardown
```

---

## 4. 執行生命週期 (Lifecycle)

當執行 `async with get_db() as db:` 時：

1.  **進入函數**：執行 `yield` 之前的程式碼（初始化資源）。
2.  **暫停並傳遞**：遇到 `yield`，將資源物件傳給 `as` 後面的變數，並暫停函數。
3.  **執行業務**：執行 `async with` 縮排塊內的程式碼。
4.  **恢復執行**：無論業務邏輯是否報錯，回到 `yield` 之後執行清理程式碼（`finally` 塊）。

---

## 5. 實戰範例程式碼 (可直接執行)

**檔名：`async_cm_study.py`**

```python
import asyncio
import logging
from contextlib import asynccontextmanager

# 設定 Logger 觀察執行順序
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)

class MockDatabase:
    async def connect(self): logger.info("[DB] 連線中...")
    async def disconnect(self): logger.info("[DB] 斷開連線...")
    async def query(self): logger.info("[DB] 執行查詢..."); return "Data"

@asynccontextmanager
async def db_session():
    db = MockDatabase()
    await db.connect()
    try:
        logger.info("  [CM] 準備 yield 資源")
        yield db
        logger.info("  [CM] 業務執行完畢，回到 CM")
    except Exception as e:
        logger.error(f"  [CM] 捕獲異常: {e}")
        raise
    finally:
        await db.disconnect()
        logger.info("  [CM] 資源已釋放")

async def main():
    logger.info("=== 開始測試 ===")
    async with db_session() as db:
        result = await db.query()
        logger.info(f"=== 取得結果: {result} ===")
    logger.info("=== 測試結束 ===")

if __name__ == "__main__":
    # 支援 VS Code / Jupyter Shift+Enter 執行環境
    try:
        loop = asyncio.get_running_loop()
        if loop.is_running():
            loop.create_task(main())
    except RuntimeError:
        asyncio.run(main())
```

---

## 6. 總結：給 C# 開發者的建議

1.  **忘掉 `new`**：在 Python 中，類別實例化就像呼叫函數一樣自然。
2.  **善用 `yield`**：`@asynccontextmanager` 讓資源管理不再需要寫冗長的類別，一個簡單的函數就能搞定。
3.  **異常處理**：務必在 `yield` 周圍使用 `try...finally`，這能確保你的 `Dispose` 邏輯在任何情況下都會執行。

---
*筆記整理於：2024 Python 技術分享會*