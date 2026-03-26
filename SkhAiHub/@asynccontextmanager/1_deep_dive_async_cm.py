import asyncio
import logging
from contextlib import asynccontextmanager

# 設定日誌，增加 Thread ID 雖然在非同步中不常用，但能增加專業感
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# --- 核心：自定義的非同步上下文管理器 ---
@asynccontextmanager
async def life_cycle_manager(name):
    """
    這是一個實驗室，用來觀察 yield 前後的變化。
    """
    logger.info(f"  [CM-{name}] >>> 步驟 1: 進入產生器，準備資源 (Setup)")
    await asyncio.sleep(0.1) # 模擬非同步 IO
    
    try:
        logger.info(f"  [CM-{name}] >>> 步驟 2: 執行 yield，將控制權交還給呼叫者")
        # yield 傳出去的值，就是 'as' 後面拿到的變數
        yield f"【資源-{name}】"
        
        logger.info(f"  [CM-{name}] >>> 步驟 4: 呼叫者執行完畢，回到產生器 (Teardown)")
    
    except Exception as e:
        logger.warning(f"  [CM-{name}] !!! 偵測到外部拋出異常: {type(e).__name__}")
        # 在這裡你可以決定要不要 re-raise 異常
        raise e
    
    finally:
        logger.info(f"  [CM-{name}] >>> 步驟 5: 執行 finally 區塊 (等同於 C# Dispose)")
        await asyncio.sleep(0.1)
        logger.info(f"  [CM-{name}] >>> 步驟 6: 資源已徹底釋放")

# --- 場景 1: 正常運作 ---
async def run_normal_case():
    logger.info("[場景 1] 開始執行正常流程")
    async with life_cycle_manager("正常件") as resource:
        logger.info(f"    [APP] 取得資源並開始工作: {resource}")
        await asyncio.sleep(0.1)
        logger.info(f"    [APP] 工作完成")
    logger.info("[場景 1] 結束\n")

# --- 場景 2: 發生錯誤 ---
async def run_error_case():
    logger.info("[場景 2] 開始執行異常流程")
    try:
        async with life_cycle_manager("故障件") as resource:
            logger.info(f"    [APP] 取得資源，但準備做壞事...")
            await asyncio.sleep(0.1)
            raise RuntimeError("天啊！程式當掉了！") 
    except RuntimeError:
        logger.error("    [APP] 在外部捕獲了剛才噴出的錯誤")
    logger.info("[場景 2] 結束\n")

async def main():
    logger.info("========== 開始實驗 ==========")
    await run_normal_case()
    await run_error_case()
    logger.info("========== 實驗結束 ==========")

if __name__ == "__main__":
    # 支援 Shift+Enter 在互動式環境執行
    try:
        loop = asyncio.get_running_loop()
        if loop.is_running():
            # 如果在 Jupyter/VS Code Interactive，直接建立 Task
            loop.create_task(main())
    except RuntimeError:
        # 如果是直接執行 .py 檔案
        asyncio.run(main())