import threading
import queue
import time

# 建立一個大小為 5 的緩衝區
buffer = queue.Queue(maxsize=5)

def producer():
    for i in range(10):
        item = f"數據-{i}"
        buffer.put(item) # 放入緩衝區，如果滿了會自動等待
        print(f"生產者：生產了 {item}")
        time.sleep(0.5)

def consumer():
    while True:
        item = buffer.get() # 從緩衝區取出，如果空了會自動等待
        if item is None: break
        print(f"消費者：處理了 {item}")
        buffer.task_done()
        time.sleep(1)

# 啟動執行緒
t1 = threading.Thread(target=producer)
t2 = threading.Thread(target=consumer)

t1.start()
t2.start()