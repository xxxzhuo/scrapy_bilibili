# 快速开始指南

本指南将帮助您快速开始使用Scrapy Bilibili爬虫项目。

## 前置条件

- Python 3.10+ （已安装）
- MySQL 5.7+ （需要单独安装）
- pip （已升级到25.3）

## 5分钟快速启动

### 步骤1：初始化数据库（必须）

```bash
# 创建数据库和表
D:/python_home/python.exe database_init.py localhost 3306 root your_password
```

**参数说明：**
- `localhost` - MySQL服务器地址
- `3306` - MySQL端口
- `root` - MySQL用户名
- `your_password` - MySQL密码（如果没有密码，留空或使用 `""` ）

**示例：**
```bash
# 如果MySQL没有设置密码
D:/python_home/python.exe database_init.py localhost 3306 root ""
```

### 步骤2：配置数据库连接

编辑 `scrapy_bilibili/settings.py`，修改数据库连接参数：

```python
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'your_password'  # 修改这里
MYSQL_DATABASE = 'bilibili'
```

### 步骤3：运行爬虫

#### 爬取视频

```bash
# 爬取关键词为"Python"的视频（存储到MySQL）
D:/python_home/python.exe -m scrapy crawl video_spider -a keyword=Python

# 爬取关键词为"编程"的视频
D:/python_home/python.exe -m scrapy crawl video_spider -a keyword=编程
```

#### 爬取UP主信息

```bash
# 爬取指定UP主信息（需要知道UP主的user_id）
D:/python_home/python.exe -m scrapy crawl author_spider -a user_ids=123456

# 爬取多个UP主
D:/python_home/python.exe -m scrapy crawl author_spider -a user_ids=123456,234567,345678
```

### 步骤4：查看爬取结果

使用MySQL客户端查看数据：

```bash
# 查看视频数据
mysql -h localhost -u root -p bilibili
# 进入MySQL后执行：
# SELECT COUNT(*) as total_videos FROM videos;
# SELECT * FROM videos LIMIT 5;

# 查看UP主数据
# SELECT COUNT(*) as total_authors FROM authors;
# SELECT * FROM authors LIMIT 5;
```

## 常用命令

```bash
# 列出所有可用爬虫
D:/python_home/python.exe -m scrapy list

# 查看爬虫的命令行帮助
D:/python_home/python.exe -m scrapy crawl video_spider -h

# 交互式测试爬虫逻辑
D:/python_home/python.exe -m scrapy shell "https://www.bilibili.com/"

# 导出数据为JSON格式（同时保存到数据库）
D:/python_home/python.exe -m scrapy crawl video_spider -a keyword=Python -o videos.json

# 增加日志输出（调试模式）
D:/python_home/python.exe -m scrapy crawl video_spider -a keyword=Python -L DEBUG
```

## 项目结构说明

```
scrapy_bilibili/
├── scrapy_bilibili/
│   ├── spiders/              # 爬虫模块
│   │   ├── video_spider.py   # 视频爬虫 - 爬取视频和UP主信息
│   │   └── author_spider.py  # UP主爬虫 - 爬取UP主详细信息
│   ├── pipelines/
│   │   └── mysql_pipeline.py # 数据存储管道 - 存储到MySQL
│   ├── database/
│   │   ├── models.py         # 数据库模型 - SQLAlchemy定义
│   │   └── connection.py     # 连接管理 - 数据库连接工具
│   ├── items.py              # 数据模型 - VideoItem和AuthorItem
│   ├── settings.py           # 全局配置 - 数据库、请求参数等
│   └── middlewares/          # 中间件 - 用户代理轮换等
├── database_init.py          # 数据库初始化脚本
├── requirements.txt          # 项目依赖
├── README.md                 # 完整文档
└── .env.example              # 配置示例

```

## 关键配置项

### settings.py 主要参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| DOWNLOAD_DELAY | 2 | 请求延迟（秒），避免IP被屏蔽 |
| CONCURRENT_REQUESTS | 16 | 最大并发请求数 |
| MYSQL_HOST | localhost | MySQL服务器地址 |
| MYSQL_PORT | 3306 | MySQL端口 |
| MYSQL_DATABASE | bilibili | 数据库名称 |
| LOG_LEVEL | INFO | 日志级别（DEBUG/INFO/WARNING） |

## 常见问题

### Q: 数据库连接失败（pymysql.err.OperationalError）？
**A:** 
1. 确保MySQL服务正在运行
2. 检查用户名和密码
3. 确保数据库存在：
   ```bash
   D:/python_home/python.exe database_init.py localhost 3306 root your_password
   ```

### Q: 选择器无法匹配（爬虫无法获取数据）？
**A:** 
B站HTML结构经常变化，需要更新选择器。使用scrapy shell测试：
```bash
D:/python_home/python.exe -m scrapy shell "https://www.bilibili.com/search/all?keyword=Python"
```

### Q: 爬虫被B站屏蔽（403或429错误）？
**A:**
1. 增加请求延迟：修改 `settings.py` 中的 `DOWNLOAD_DELAY`
2. 减少并发数：降低 `CONCURRENT_REQUESTS`
3. 使用代理（可选）

### Q: 如何只爬取特定UP主的视频？
**A:** 
先爬取UP主信息，然后在 `author_spider.py` 的 `parse_author_videos()` 方法中处理。

## 数据库表结构

### authors表（UP主信息）
- user_id: 用户ID (唯一，外键)
- nickname: 昵称
- followers: 粉丝数
- verified: 是否认证
- created_date: 账号创建时间

### videos表（视频信息）
- bv_id: B站视频BV号 (唯一)
- title: 视频标题
- author_id: UP主ID (外键关联)
- view_count: 播放量
- like_count: 点赞数
- upload_date: 上传时间

## 获取UP主user_id

方法1：从B站个人主页URL获取
```
https://space.bilibili.com/123456  <- 123456 就是 user_id
```

方法2：先爬取视频，获取author_id

## 性能优化建议

1. **调整延迟**：平衡速度和服务器压力
   ```python
   DOWNLOAD_DELAY = 1  # 最多1秒请求一次
   ```

2. **启用缓存**：避免重复请求
   ```python
   HTTPCACHE_ENABLED = True
   ```

3. **减少输出日志**：提高性能
   ```python
   LOG_LEVEL = 'WARNING'
   ```

## 下一步

- 查看 `README.md` 了解完整文档
- 查看 `scrapy_bilibili/spiders/video_spider.py` 了解爬虫实现
- 修改选择器以适应当前B站页面结构
- 添加新的爬虫或管道

## 获取帮助

- Scrapy官方文档: https://docs.scrapy.org/
- B站API文档: 搜索"bilibili api"
- 项目文档: 查看 `.github/copilot-instructions.md`

---

祝您爬虫之旅愉快！🚀
