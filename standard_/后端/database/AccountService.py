import time
import traceback

from database.DbHelper import UserAccount
from sqlalchemy import func, exists
from sqlalchemy import or_

class AccountService:
    def __init__(self, session):
        self.session = session

    def queryAcc(self, address):
        res = self.session.query(UserAccount).filter(UserAccount.address == address).first()
        return res

    def saveMemory2Db(self, memoryAccounts): # 将内存中的所有数据存储到数据库中
        accountsInDb = self.session.query(UserAccount).all()
        accounInDbDict = {}
        for account in accountsInDb:
            address = account.address
            accounInDbDict[address] = account

        for (address, accountInMemory) in memoryAccounts.items():
            #print(accountInMemory)
            address = accountInMemory.address
            try:
                accountInDb = accounInDbDict.get(address, None)
                if accountInDb:
                    memoryAccount = memoryAccounts[address]


                    accountInDb.address = memoryAccount.address
                    accountInDb.proxy = memoryAccount.proxy
                    accountInDb.token = memoryAccount.token
                    accountInDb.runtimes = memoryAccount.runtimes
                    accountInDb.allRuntimes = memoryAccount.allRuntimes
                    accountInDb.lastRunTime = memoryAccount.lastRunTime
                    accountInDb.nextRunTime = memoryAccount.nextRunTime
                    accountInDb.user_agent = memoryAccount.user_agent
                    accountInDb.tokenExpireTime = memoryAccount.tokenExpireTime
                    accountInDb.momo = memoryAccount.momo
                else:
                    self.session.add(accountInMemory)
            except:
                traceback.print_exc()

        self.session.commit()


    def getInfo(self, pageSize, pageCount):
        offset_value = (pageCount - 1) * pageSize
        res = self.session.query(UserAccount).limit(pageSize).offset(offset_value).all()
        return res

    def getAccountCount(self):
        user_count = self.session.query(func.count(UserAccount.address)).scalar()
        return user_count


    def closeSession(self):
        self.session.close()