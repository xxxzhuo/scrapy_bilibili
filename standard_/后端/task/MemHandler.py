import time
import random
import Constants
from database.AccountService import AccountService
from database.DbHelper import DbHelper

class MemHandler:
    def __init__(self):
        self.data_pool = {}
        self.limit = Constants.EACH_ROUND_TAKE_LIMIT # 每条数据的限制条数

    def load(self): # 从数据库加载所有数据存储到当前的data_pool中
        account_service = AccountService(DbHelper.getInstance().getSession())
        pageSize = 100
        pageCount = 1
        totalDataCount = account_service.getAccountCount()
        print("共有" + str(totalDataCount) + "条数据要加载到内存中, 请稍等...")

        while len(self.data_pool.keys()) < totalDataCount:
            res = account_service.getInfo(pageSize=pageSize, pageCount=pageCount)
            for data in res:
                self.data_pool[data.address] = data
            pageCount += 1

        print("加载完毕，当前内存中共有" + str(len(self.data_pool.keys())) + "条数据")

    def save2Db(self): # 将内存中的数据存储到数据库中
        print("开始将内存数据写入数据库, 当前内存中共有" + str(len(self.data_pool.keys())) + "条数据...")
        account_service = AccountService(DbHelper.getInstance().getSession())
        account_service.saveMemory2Db(self.data_pool)
        print("内存数据同步到数据库完成！")

    def getToPlayAccounts(self):  # 获取需要闯关的账户
        validkeys = []
        currTime = int(time.time())

        for key, value in self.data_pool.items():
            if currTime - value.nextRunTime > 0:
                validkeys.append(key)

            if len(validkeys) >= self.limit and currTime < value.tokenExpireTime:
                return validkeys
        return validkeys


if __name__ == '__main__':
    memHandler = MemHandler()
    memHandler.load()
    memHandler.save2Db()





