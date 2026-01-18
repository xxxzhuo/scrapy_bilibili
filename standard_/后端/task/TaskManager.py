
import random
import time
import traceback

from concurrent.futures import ThreadPoolExecutor

import Constants
from Bot import Bot

from task.MemHandler import MemHandler
from utils.ua_gen import UA

thread_pool = ThreadPoolExecutor(max_workers=8000)  # 使用线程池来完成任务


class TASK_TYPE:
    UNKNOWN = 0
    CONTRACT = 1
    CAPSULE = 2
    SWAP = 3


class TaskManager:  # 任务调度函数
    def __init__(self):
        self.memHandler = MemHandler()
        self.memHandler.load()  # 加载数据到内存中

    def execPlayTask(self):
        userAccounts = self.memHandler.getToPlayAccounts()
        for address in userAccounts:
            thread_pool.submit(self.taskplay, address)

    def taskplay(self, address):
        try:
            if not self.memHandler.data_pool[address].user_agent:
                self.memHandler.data_pool[address].user_agent = UA.new()

            print(f"账号{address} 执行闯关任务")

            currTime = int(time.time())
            token = self.memHandler.data_pool[address].token
            proxy = self.memHandler.data_pool[address].proxy

            bot = Bot(token=token, user_agent=self.memHandler.data_pool[address].user_agent, proxy=proxy)
            playing, under_loot_status, lootOptions, all_resp_data = bot.getStatus()
            if playing: # 如果正在游戏过程中，则进行逻辑处理
                if under_loot_status and lootOptions and len(lootOptions) > 0: # 如果可以选装备，则进行选装备
                    print("当前正在选装备，挑选最优装备中...")
                    best_loot_choice = bot.getBestLootChoice(all_data=all_resp_data) # 获取最优的装备选择
                    bot.chooseReward(loot_choice=best_loot_choice)
                    return
                else: # 如果不能选装备，那就代表正在战斗
                    print("当前正在战斗，挑选最优出招中...")
                    best_card_choice = bot.getBestCardChoice(all_data=all_resp_data)  # 获取最优的出招选择
                    bot.postCard(card=best_card_choice)
                    return


            if not playing: # 如果不在游戏中，则进游戏
                print(f"当前账号{address}不在游戏中，尝试进入关卡...")
                enter_success, _ = bot.enterGame()
                print(enter_success)
                if enter_success:
                    self.memHandler.data_pool[address].allRuntimes += 1
                    self.memHandler.data_pool[address].runtimes = (self.memHandler.data_pool[address].runtimes + 1) % 6
                    return
                else:
                    self.memHandler.data_pool[address].lastRunTime = currTime
                    self.memHandler.data_pool[address].nextRunTime = currTime + Constants.ONE_DAY + random.randint(1, 2 * 60 * 60)
                    return

            print(f"账号{address} 执行闯关任务完毕")
        except:

            traceback.print_exc()

    def execSave2Db(self):  # 将内存中的数据同步到数据库中
        try:
            self.memHandler.save2Db()
        except:
            traceback.print_exc()
