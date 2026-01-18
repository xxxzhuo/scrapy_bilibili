# Scrapy Bilibili爬虫项目

这是一个Scrapy爬虫项目，用于抓取B站（bilibili.com）视频数据及相关作者信息，并存储到MySQL数据库。

## 功能特性

- ✅ 抓取B站视频元数据（BV号、标题、简介、统计数据等）
- ✅ 爬取UP主/作者信息（用户ID、昵称、粉丝数、创建时间等）
- ✅ 建立视频与作者的关联关系
- ✅ 所有数据持久化到MySQL数据库
- ✅ 支持用户代理轮换，避免IP被屏蔽
- ✅ 实现请求延迟和速率限制
- ✅ 数据去重和冲突处理

## 项目结构

```
scrapy_bilibili/
├── scrapy_bilibili/          # 主项目包
│   ├── spiders/              # 爬虫模块
│   │   ├── video_spider.py   # 视频爬虫
│   │   └── author_spider.py  # 作者爬虫
│   ├── pipelines/            # 数据管道
│   │   └── mysql_pipeline.py # MySQL存储管道
│   ├── middlewares/          # 中间件
│   │   └── __init__.py       # 自定义中间件
│   ├── database/             # 数据库模块
│   │   ├── models.py         # SQLAlchemy ORM模型
│   │   └── connection.py     # 数据库连接管理
│   ├── items.py              # 数据模型定义
│   ├── settings.py           # 全局配置
│   └── __init__.py
├── database_init.py          # 数据库初始化脚本
├── requirements.txt          # 项目依赖
└── README.md                 # 本文件
```

## 安装步骤

### 1. 克隆项目

```bash
git clone <repo_url>
cd scrapy_bilibili
```

### 2. 安装依赖

```bash
# 使用找到的Python路径
D:/python_home/python.exe -m pip install -r requirements.txt
```

### 3. 初始化数据库

```bash
# 创建MySQL数据库和表
D:/python_home/python.exe database_init.py localhost 3306 root your_password
```

### 4. 配置settings.py

编辑 `scrapy_bilibili/settings.py` 中的数据库连接参数：

```python
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'your_password'  # 修改为实际密码
MYSQL_DATABASE = 'bilibili'
```

## 使用方法

### 运行爬虫

#### 1. 爬取视频信息

```bash
# 爬取Python相关的视频
D:/python_home/python.exe -m scrapy crawl video_spider -a keyword=Python

# 保存为JSON文件
D:/python_home/python.exe -m scrapy crawl video_spider -a keyword=编程 -o videos.json
```

#### 2. 爬取UP主信息

```bash
# 爬取指定UP主信息（user_id为UP主的用户ID）
D:/python_home/python.exe -m scrapy crawl author_spider -a user_ids=123456,234567

# 单个UP主
D:/python_home/python.exe -m scrapy crawl author_spider -a user_ids=123456
```

### 查看爬虫列表

```bash
D:/python_home/python.exe -m scrapy list
```

### 调试爬虫

```bash
# 交互式测试爬虫逻辑
D:/python_home/python.exe -m scrapy shell "https://www.bilibili.com/..."
```

## 数据库设计

### 作者表（authors）

| 字段 | 类型 | 说明 |
|------|------|------|
| user_id | INT | 用户ID（唯一）|
| nickname | VARCHAR | 昵称 |
| followers | INT | 粉丝数 |
| following | INT | 关注数 |
| video_count | INT | 视频数 |
| verified | BOOLEAN | 是否认证 |
| created_date | DATETIME | 账号创建时间 |
| crawl_time | DATETIME | 爬取时间 |

### 视频表（videos）

| 字段 | 类型 | 说明 |
|------|------|------|
| bv_id | VARCHAR | BV号（唯一）|
| title | VARCHAR | 视频标题 |
| author_id | INT | UP主ID（外键） |
| view_count | INT | 播放量 |
| like_count | INT | 点赞数 |
| upload_date | DATETIME | 上传时间 |
| crawl_time | DATETIME | 爬取时间 |

## 配置说明

### settings.py主要配置项

```python
# 请求延迟（秒）
DOWNLOAD_DELAY = 2

# 最大并发请求数
CONCURRENT_REQUESTS = 16

# 数据库连接
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = ''
MYSQL_DATABASE = 'bilibili'

# 日志级别
LOG_LEVEL = 'INFO'

# 用户代理列表（支持轮换）
USER_AGENT_LIST = [...]
```

## B站反爬虫对策

项目已内置以下反爬虫措施：

1. **用户代理轮换** - 随机选择用户代理
2. **请求延迟** - 配置DOWNLOAD_DELAY
3. **请求头伪装** - 设置合理的Referer和Accept-Language
4. **代理支持** - 可选配置代理列表
5. **速率限制** - 通过CONCURRENT_REQUESTS控制并发

## 常见问题

### Q: 爬虫无法访问B站？
A: 
- 检查网络连接
- 确认user-agent正确
- 检查是否被IP屏蔽（增加延迟）
- 尝试使用代理

### Q: 数据库连接失败？
A:
- 确保MySQL服务运行中
- 检查用户名和密码
- 验证数据库是否存在

### Q: 选择器无法匹配？
A:
- B站HTML结构频繁变化
- 使用 `scrapy shell` 测试选择器
- 更新选择器以适应当前页面结构

## 注意事项

1. **遵守法律和规则** - 遵守B站用户协议和robots.txt
2. **适当延迟** - 实施合理的请求延迟，避免给服务器造成压力
3. **数据使用** - 爬取数据仅供学习和研究使用
4. **监控爬虫** - 定期检查爬虫日志，及时调整参数

## 开发指南

### 添加新爬虫

1. 在 `spiders/` 目录创建新爬虫文件
2. 在 `items.py` 中定义数据模型（如需要）
3. 实现爬虫逻辑和解析方法
4. 在 `settings.py` 中注册pipeline

### 修改数据库模式

1. 编辑 `database/models.py` 中的SQLAlchemy模型
2. 或直接修改 `database_init.py` 中的SQL语句
3. 重新运行初始化脚本

## 依赖项

- Scrapy >= 2.11.0
- pymysql >= 1.1.0
- SQLAlchemy >= 2.0.0
- requests >= 2.31.0
- BeautifulSoup4 >= 4.12.0
- lxml >= 4.9.0

## 许可证

MIT License

## 作者

Scrapy Bilibili Project

## 更新日志

### v1.0.0 (2024-01-16)
- 初始版本发布
- 实现视频和作者爬虫
- MySQL数据库存储
- 反爬虫措施
