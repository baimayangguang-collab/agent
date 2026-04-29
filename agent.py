# Multi-Agent 协同运营自动化系统（简化可运行版本）
# 功能：任务分发 + 多Agent执行 + 状态监控 + 日志 + 简单调度

import threading
import queue
import time
import uuid
from datetime import datetime

# =====================
# Task 定义
# =====================
class Task:
    def __init__(self, task_type, payload):
        self.id = str(uuid.uuid4())
        self.type = task_type
        self.payload = payload
        self.status = "pending"
        self.result = None

    def __repr__(self):
        return f"<Task {self.id[:6]} type={self.type} status={self.status}>"


# =====================
# Agent 基类
# =====================
class BaseAgent(threading.Thread):
    def __init__(self, name, task_queue, result_queue):
        super().__init__()
        self.name = name
        self.task_queue = task_queue
        self.result_queue = result_queue
        self.running = True

    def run(self):
        while self.running:
            try:
                task = self.task_queue.get(timeout=1)
                print(f"[{self.name}] 接收到任务: {task}")
                task.status = "running"
                result = self.handle(task)
                task.status = "done"
                task.result = result
                self.result_queue.put(task)
            except queue.Empty:
                continue

    def handle(self, task):
        raise NotImplementedError

    def stop(self):
        self.running = False


# =====================
# 不同类型 Agent
# =====================
class DataAgent(BaseAgent):
    def handle(self, task):
        time.sleep(1)
        return f"Data processed: {task.payload}"


class ContentAgent(BaseAgent):
    def handle(self, task):
        time.sleep(2)
        return f"Content generated: {task.payload}"


class AnalysisAgent(BaseAgent):
    def handle(self, task):
        time.sleep(1.5)
        return f"Analysis result: {task.payload}"


# =====================
# 调度器（核心）
# =====================
class Scheduler:
    def __init__(self):
        self.task_queue = queue.Queue()
        self.result_queue = queue.Queue()
        self.agents = []

    def register_agent(self, agent):
        self.agents.append(agent)

    def start(self):
        for agent in self.agents:
            agent.start()

    def stop(self):
        for agent in self.agents:
            agent.stop()

    def submit_task(self, task):
        print(f"[Scheduler] 提交任务: {task}")
        self.task_queue.put(task)

    def monitor_results(self):
        while True:
            try:
                task = self.result_queue.get(timeout=2)
                print(f"[Result] {task} => {task.result}")
            except queue.Empty:
                break


# =====================
# 简单任务路由
# =====================
class Router:
    def __init__(self, scheduler):
        self.scheduler = scheduler

    def route(self, task):
        # 根据类型路由（可以扩展成AI决策）
        self.scheduler.submit_task(task)


# =====================
# 日志模块
# =====================
class Logger:
    @staticmethod
    def log(message):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")


# =====================
# 主程序
# =====================
def main():
    scheduler = Scheduler()

    # 创建共享队列
    task_queue = scheduler.task_queue
    result_queue = scheduler.result_queue

    # 注册 Agent
    scheduler.register_agent(DataAgent("DataAgent", task_queue, result_queue))
    scheduler.register_agent(ContentAgent("ContentAgent", task_queue, result_queue))
    scheduler.register_agent(AnalysisAgent("AnalysisAgent", task_queue, result_queue))

    scheduler.start()

    router = Router(scheduler)

    # 模拟任务
    tasks = [
        Task("data", "用户数据清洗"),
        Task("content", "生成营销文案"),
        Task("analysis", "用户行为分析"),
        Task("content", "写一篇博客"),
    ]

    for t in tasks:
        router.route(t)

    # 等待执行
    time.sleep(5)

    scheduler.monitor_results()
    scheduler.stop()


if __name__ == "__main__":
    main()
