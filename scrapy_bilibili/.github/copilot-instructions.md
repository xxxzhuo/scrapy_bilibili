# Copilot Instructions for Scrapy Bilibili Project

## Project Overview
这是一个Scrapy爬虫项目，用于抓取B站（bilibili.com）视频数据及相关作者信息，并存储到MySQL数据库。主要功能包括：
- 提取视频元数据（BV号、标题、简介、统计数据等）
- 抓取作者/UP主信息（用户ID、昵称、粉丝数、创建时间等）
- 建立视频与作者的关联关系
- 所有数据持久化到MySQL

## Architecture & Key Components

### Core Structure
- **spiders/**: Scrapy爬虫实现
  - `video_spider.py`: 抓取视频列表和视频详情
  - `author_spider.py`: 抓取UP主/作者信息
- **pipelines/**: 数据处理管道
  - `mysql_pipeline.py`: MySQL数据库存储管道（核心）
- **middlewares/**: 中间件
  - 用户代理轮换、请求头管理、反爬虫策略
- **settings.py**: Scrapy全局配置（数据库连接、并发、延迟等）
- **items.py**: 数据模型定义
  - `VideoItem`: 视频信息（bv_id, title, description, duration, view_count, like_count, author_id等）
  - `AuthorItem`: 作者信息（user_id, nickname, followers, description等）
- **database/**: 数据库相关
  - `models.py`: SQLAlchemy ORM模型定义
  - `connection.py`: MySQL连接管理

### Key Integration Points
- **Bilibili API/网页解析**: 混合使用HTML解析和HTTP API调用获取视频和作者数据
- **用户代理和请求头**: 关键用于避免被B站屏蔽，在middlewares/settings中配置
- **频率限制**: 通过`DOWNLOAD_DELAY`和`CONCURRENT_REQUESTS`实现请求延迟
- **MySQL数据库**: 
  - 连接字符串格式: `mysql+pymysql://user:password@localhost:3306/bilibili`
  - 在`settings.py`中配置`MYSQL_*`参数
  - `pipelines.py`中实现数据插入/更新逻辑，处理重复数据和外键关系
- **代理支持**: 可选的代理轮换配置用于突破IP限制

## Development Workflows

### Running Spiders
```bash
# 查看可用爬虫列表
scrapy list

# 运行特定爬虫
scrapy crawl spider_name -o output.json

# 使用自定义设置运行爬虫
scrapy crawl spider_name -s DOWNLOAD_DELAY=2 -o output.json

# 交互式调试爬虫逻辑
scrapy shell 'https://bilibili.com/...'
```

### Configuration
- 在`settings.py`中配置全局设置（延迟、用户代理、中间件）
- 使用`-s`标志临时覆盖设置
- 设置`USER_AGENT`、`DOWNLOAD_DELAY`和`PROXY_LIST`
- 配置MySQL连接参数：
  ```python
  MYSQL_HOST = 'localhost'
  MYSQL_PORT = 3306
  MYSQL_USER = 'root'
  MYSQL_PASSWORD = 'password'
  MYSQL_DATABASE = 'bilibili'
  ```

### Testing & Debugging
- 使用`scrapy shell`交互式测试选择器和请求
- 检查`LOG_LEVEL`设置，调试时设为DEBUG
- 验证选择器是否适配当前B站HTML结构（页面结构频繁变化）
- 使用MySQL客户端验证数据是否正确入库：
  ```bash
  mysql -h localhost -u root -p bilibili -e "SELECT COUNT(*) FROM videos; SELECT COUNT(*) FROM authors;"
  ```

## Project-Specific Conventions

### Naming Patterns
- 爬虫名称: `snake_case` (例: `video_spider`, `author_spider`)
- Item类: `PascalCase` (例: `VideoItem`, `AuthorItem`)
- Pipeline方法: `process_*_item()`约定

### Bilibili-Specific Considerations
- **页面结构变化**: B站频繁更新HTML；选择器可能失效
- **频率限制**: 遵守规范，实施适当延迟避免IP被屏蔽
- **API vs爬虫**: 优先使用B站公开API，其次才是HTML解析
- **视频URL**: 不同内容类型有不同URL模式（视频、直播、频道）
- **语言/编码**: 处理中文字符（UTF-8）；检查响应编码

### Data Extraction Patterns
- 根据HTML结构稳定性选择XPath或CSS选择器
- 常见字段: BV/AV号、标题、创作者、播放量、上传时间、标签
- 优雅地处理缺失/动态内容（部分字段通过JavaScript加载）

### Database Schema (MySQL)
关键表结构（需在`models.py`中定义）：
```sql
-- 视频表
CREATE TABLE videos (
  id INT PRIMARY KEY AUTO_INCREMENT,
  bv_id VARCHAR(20) UNIQUE,
  av_id INT,
  title VARCHAR(255),
  description TEXT,
  duration INT,
  view_count INT,
  like_count INT,
  upload_date DATETIME,
  author_id INT,
  FOREIGN KEY (author_id) REFERENCES authors(id)
);

-- 作者表
CREATE TABLE authors (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT UNIQUE,
  nickname VARCHAR(100),
  followers INT,
  created_date DATETIME,
  description TEXT
);
```

### Pipeline Logic (`mysql_pipeline.py`)
- 检查重复数据（根据BV号/user_id）
- 处理外键关系（视频→作者）
- 使用事务确保数据一致性
- 错误时回滚，避免部分数据写入

## Dependencies & External Tools
- **Scrapy**: 网页爬虫核心框架
- **pymysql**: MySQL数据库驱动
- **SQLAlchemy**: ORM框架（可选，用于数据库模型定义）
- **Requests**: HTTP库（补充Scrapy的API调用）
- **BeautifulSoup4**: 可选，用于复杂HTML解析
- **lxml**: XPath选择器支持

## Common Tasks

### Adding a New Spider
1. 在`spiders/`目录创建爬虫文件
2. 如果是新的数据类型，在`items.py`中定义Item类
3. 根据目标B站页面结构添加自定义选择器
4. 如果需要新的数据处理，在`settings.py`中配置pipeline
5. 在完整爬取前用`scrapy shell`进行测试

### Handling Bilibili's Anti-Scraping
- 随机化请求之间的延迟
- 轮换用户代理
- 必要时启用代理轮换
- 遵守robots.txt和服务条款
- 监控429/403响应（频率限制指示）

### Working with MySQL Pipeline
1. 在`settings.py`中配置MySQL连接参数
2. 在`pipelines.py`的`process_item()`中：
   - 验证必需字段
   - 检查重复数据（使用UNIQUE约束或SELECT查询）
   - 如果引用作者，先确保作者记录存在
   - 执行INSERT或UPDATE操作
3. 在`database/models.py`中定义SQLAlchemy模型（可选）
4. 使用`mysql.connector`或`pymysql`管理连接

## File References
- **Key Config**: `settings.py`, `middlewares.py`
- **Item Models**: `items.py`
- **Spider Examples**: `spiders/*.py`
- **Data Processing**: `pipelines.py`
- **Database**: `database/models.py`, `database/connection.py`
