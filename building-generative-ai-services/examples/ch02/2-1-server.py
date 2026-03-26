import asyncio
import logging
import sys
import uvicorn
from fastapi import FastAPI, Query
from openai import AsyncOpenAI  # 使用非同步版本
import os

# 1. 配置 Logger：讓你清楚看到執行順序
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Service")

# 建議從環境變數讀取 API Key
# 在終端機執行: export OPENAI_API_KEY='your_key'
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your_api_key_here")
client = AsyncOpenAI(api_key=OPENAI_API_KEY)

@app.on_event("startup")
async def startup_event():
    logger.info(">>> 服務正在啟動... 準備初始化資源")

@app.get("/")
async def root_controller():
    logger.info("收到健康檢查請求 (Root)")
    return {"status": "healthy", "version": "1.0.0"}

@app.get("/chat")
async def chat_controller(prompt: str = Query("Inspire me", description="提問的內容")):
    """
    這是主要的 Chat 接口
    """
    logger.info(f"收到聊天請求，使用者輸入: {prompt}")
    
    try:
        logger.info("正在呼叫 OpenAI API (非同步等待中...)")
        # 使用 await，這不會阻塞其他請求進入 FastAPI
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt},
            ],
        )
        
        statement = response.choices[0].message.content.strip()
        logger.info("成功取得 OpenAI 回覆")
        
        return {
            "success": True,
            "statement": statement
        }
        
    except Exception as e:
        logger.error(f"處理請求時發生錯誤: {str(e)}")
        return {"success": False, "error": "Internal Server Error"}

# --- 為了讓你能在互動式環境 (Shift+Enter) 直接執行的區塊 ---
async def main():
    logger.info("啟動 Uvicorn 伺服器...")
    config = uvicorn.Config(app, host="127.0.0.1", port=8000, log_level="info")
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    logger.info("程式進入點 __main__ 觸發")
    try:
        # 嘗試獲取目前正在運行的 Event Loop (針對 Jupyter/VSCode Interactive)
        loop = asyncio.get_running_loop()
        if loop.is_running():
            logger.info("偵測到運行中的 Event Loop，建立新任務...")
            loop.create_task(main())
    except RuntimeError:
        # 如果沒有運行的 Loop，則使用標準的 asyncio.run
        logger.info("無運行中的 Event Loop，啟動標準 asyncio.run")
        asyncio.run(main())