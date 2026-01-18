import urllib3

from Constants import parse_jwt

# 禁用urllib3警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
import traceback
import warnings

warnings.filterwarnings("ignore")

from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask, request, jsonify, render_template

from database.DbHelper import DbHelper, UserAccount

from task.TaskManager import TaskManager
from flask_cors import CORS

app = Flask(__name__, static_folder='templates', template_folder="templates", static_url_path="/")
# app = Flask(__name__)

CORS(app)



@app.route("/")
def index():
    return render_template("index.html")


#@app.route("/info", methods=["GET"])
@app.route("/api/info", methods=["GET"])
def info():
    params = request.args
    pageSize = int(params["pageSize"])
    pageCount = int(params["pageCount"])
    startOffset = (pageCount - 1) * pageSize
    endOffset = pageCount * pageSize
    datas = list(taskManager.memHandler.data_pool.values())
    res = []
    for i in range(len(datas)):
        if i < startOffset:
            continue
        if i >= endOffset:
            continue
        tmp = datas[i]
        # print(tmp)
        data2Add = {"address": tmp.address,
                    "runtimes": tmp.runtimes,
                    "allRuntimes": tmp.allRuntimes,
                    "lastRunTime": tmp.lastRunTime,
                    "nextRunTime": tmp.nextRunTime,
                    "tokenExpireTime": tmp.tokenExpireTime,
                    "momo": tmp.momo
                    }

        res.append(data2Add)
    return {"data": res, "count": len(datas)}


@app.route("/api/addAccounts", methods=["POST"])
#@app.route("/addAccounts", methods=["POST"])
def addAccounts():
    # 确保请求中有JSON数据
    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    # 解析JSON数据
    datas = request.get_json()
    for data in datas:
        try:

            momo = data['momo']
            token = data['token']
            proxy = data['proxy']
            decoded_jwt = parse_jwt(data['token'])
            address = decoded_jwt['payload']['address']
            tokenExpireTime = int(decoded_jwt['payload']['exp'])


            if taskManager.memHandler.data_pool.get(address, None):
                taskManager.memHandler.data_pool[address].momo = momo
                taskManager.memHandler.data_pool[address].token = token
                taskManager.memHandler.data_pool[address].tokenExpireTime = tokenExpireTime
                taskManager.memHandler.data_pool[address].proxy = proxy
            else:
                account = UserAccount()
                account.address = address
                account.momo = momo
                account.token = token
                account.proxy = proxy
                account.tokenExpireTime = tokenExpireTime
                taskManager.memHandler.data_pool[address] = account
        except:
            traceback.print_exc()
    print(f"存数据库!")
    taskManager.memHandler.save2Db()
    taskManager.memHandler.data_pool = {}
    taskManager.memHandler.load()

    DbHelper.getInstance().getSession().close()

    # 返回响应
    return jsonify({"msg": "Data received"}), 200



if __name__ == '__main__':  # 高级138经验
    taskManager = TaskManager()
    scheduler = BackgroundScheduler()
    scheduler.add_job(taskManager.execSave2Db, 'interval', seconds=90)  # 90秒存储一次数据
    scheduler.add_job(taskManager.execPlayTask, 'interval', seconds=15)  # 执行游玩操作


    DbHelper.getInstance()
    scheduler.start()  # 定义周期任务
    app.run(debug=True, threaded=True, use_reloader=False, host="0.0.0.0", port=5561)



