# MySQL 完整安装和使用教程

## 📋 目录
1. [MySQL 简介](#简介)
2. [Windows 安装](#windows-安装)
3. [基本命令](#基本命令)
4. [与项目集成](#与项目集成)

---

## 简介

MySQL 是全球最流行的开源关系型数据库，特点：
- ✅ **免费开源** - 无需付费
- ✅ **跨平台** - Windows、Linux、macOS 都支持
- ✅ **高性能** - 快速查询和存储
- ✅ **可靠性** - 数据安全和完整性保证
- ✅ **易用性** - 简单的 SQL 语言

---

## Windows 安装

### 方案 1：使用 MySQL 官方安装程序（推荐新手）

#### 第 1 步：下载 MySQL
1. 访问官方下载页面：https://dev.mysql.com/downloads/mysql/
2. 选择 **Windows (x86, 64-bit)** 版本
3. 下载 **MySQL Community Server 8.0** 或更新版本

**下载链接（直接下载）：**
```
https://dev.mysql.com/downloads/file/?id=513159  # MySQL 8.0 MSI 安装程序
```

#### 第 2 步：运行安装程序
1. 双击下载的 `.msi` 文件
2. 选择 **Setup Type**：
   - 推荐选择 **Developer Default**（包含所有开发工具）
3. 选择 **MySQL Server 8.0** 并继续安装

#### 第 3 步：配置 MySQL 服务
1. **MySQL Server Configuration**：
   - Config Type：选择 **Development Machine**
   - Port：保持默认 **3306**
   - MySQL X Protocol Port：保持默认 **33060**

2. **MySQL Server User Accounts**：
   - Username：**root**
   - Password：**自己设置一个强密码**（记住它！）
   - 可选：添加其他用户

3. **Windows Service**：
   - Service Name：**MySQL80**（或其他版本号）
   - 勾选 **Start the MySQL Server at System Startup**

#### 第 4 步：安装完成
- 安装程序会自动启动 MySQL 服务
- 在 Windows 任务栏中可以看到 MySQL 图标

---

### 方案 2：使用 Chocolatey（Windows 包管理器）

如果你已安装 Chocolatey，可以快速安装：

```powershell
# 以管理员身份打开 PowerShell，运行：
choco install mysql -y
```

---

### 方案 3：使用 Docker（最简单，推荐）

如果你已安装 Docker，可以一条命令启动 MySQL：

```bash
docker run -d \
  --name mysql \
  -e MYSQL_ROOT_PASSWORD=your_password \
  -p 3306:3306 \
  mysql:8.0
```

---

## 基本命令

### 连接到 MySQL

#### 方式 1：使用 MySQL 命令行
```bash
mysql -h localhost -u root -p
# 然后输入密码
```

#### 方式 2：使用 MySQL Workbench（图形化工具）
1. 打开 MySQL Workbench
2. 点击 **"+"** 创建新连接
3. 输入连接信息：
   - Connection Name: `Local MySQL`
   - Hostname: `localhost`
   - Port: `3306`
   - Username: `root`
   - Password: 点击 **Store in Vault** 输入密码
4. 点击 **Test Connection** 测试
5. 点击 **OK** 保存

---

### 常用 SQL 命令

#### 1. 数据库操作

```sql
-- 查看所有数据库
SHOW DATABASES;

-- 创建数据库
CREATE DATABASE bilibili;

-- 选择数据库
USE bilibili;

-- 删除数据库
DROP DATABASE bilibili;

-- 查看当前数据库
SELECT DATABASE();
```

#### 2. 表操作

```sql
-- 查看所有表
SHOW TABLES;

-- 创建表（视频表）
CREATE TABLE videos (
  id INT PRIMARY KEY AUTO_INCREMENT,
  bv_id VARCHAR(20) UNIQUE NOT NULL,
  av_id INT,
  title VARCHAR(255),
  description TEXT,
  duration INT,
  view_count INT DEFAULT 0,
  like_count INT DEFAULT 0,
  upload_date DATETIME,
  author_id INT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建表（作者表）
CREATE TABLE authors (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT UNIQUE NOT NULL,
  nickname VARCHAR(100),
  followers INT DEFAULT 0,
  avatar_url VARCHAR(500),
  description TEXT,
  created_date DATETIME,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 查看表结构
DESCRIBE videos;
DESC authors;

-- 删除表
DROP TABLE videos;
```

#### 3. 数据操作

```sql
-- 查询数据
SELECT * FROM videos;
SELECT title, view_count FROM videos;
SELECT * FROM videos WHERE view_count > 1000000;

-- 插入数据
INSERT INTO videos (bv_id, title, view_count) 
VALUES ('BV1234567890', 'Python 教程', 1000000);

-- 更新数据
UPDATE videos SET view_count = 2000000 WHERE bv_id = 'BV1234567890';

-- 删除数据
DELETE FROM videos WHERE view_count < 1000;

-- 统计数据
SELECT COUNT(*) FROM videos;
SELECT SUM(view_count) FROM videos;
SELECT AVG(like_count) FROM videos;
SELECT MAX(view_count), MIN(view_count) FROM videos;
```

#### 4. 高级查询

```sql
-- 带条件的查询
SELECT * FROM videos 
WHERE view_count > 1000000 AND like_count > 10000
ORDER BY view_count DESC
LIMIT 10;

-- 连接查询（视频与作者）
SELECT v.title, a.nickname, v.view_count
FROM videos v
JOIN authors a ON v.author_id = a.id
ORDER BY v.view_count DESC
LIMIT 5;

-- 分组统计
SELECT author_id, COUNT(*) as video_count, AVG(view_count) as avg_views
FROM videos
GROUP BY author_id
ORDER BY video_count DESC;
```

---

## 与项目集成

### 步骤 1：修改项目配置

编辑 `backend/app.py` 文件：

```python
# 修改数据库连接字符串
DATABASE_URL = 'mysql+pymysql://root:your_password@localhost:3306/bilibili'
```

其中：
- `root` - MySQL 用户名
- `your_password` - 你设置的 MySQL 密码
- `localhost` - MySQL 服务器地址
- `3306` - MySQL 端口（默认）
- `bilibili` - 数据库名称

### 步骤 2：创建数据库

```bash
mysql -u root -p -e "CREATE DATABASE bilibili;"
```

### 步骤 3：安装 Python 依赖

```bash
pip install pymysql sqlalchemy flask-sqlalchemy
```

### 步骤 4：初始化数据库表

```python
# 在 Python 中运行
from backend.app import db
db.create_all()
```

### 步骤 5：验证连接

```bash
mysql -u root -p bilibili -e "SHOW TABLES;"
```

---

## 常见问题

### Q1：忘记了 MySQL 密码怎么办？

**方案 1：重置密码（Windows）**
```powershell
# 以管理员身份运行，停止 MySQL 服务
net stop MySQL80

# 编辑 my.ini 文件，在 [mysqld] 下添加：
# skip-grant-tables

# 重启 MySQL
net start MySQL80

# 连接到 MySQL（无需密码）
mysql -u root

# 重置密码
FLUSH PRIVILEGES;
ALTER USER 'root'@'localhost' IDENTIFIED BY 'new_password';
EXIT;

# 删除 my.ini 中的 skip-grant-tables 行
# 重启 MySQL
net stop MySQL80
net start MySQL80
```

**方案 2：重新安装 MySQL**
- 卸载当前 MySQL
- 重新安装并设置新密码

### Q2：MySQL 服务无法启动

```powershell
# 检查服务状态
Get-Service | findstr MySQL

# 手动启动服务
net start MySQL80

# 查看错误日志
# 通常位于：C:\ProgramData\MySQL\MySQL Server 8.0\Data\*.err
```

### Q3：连接被拒绝错误

```
ERROR 1045 (28000): Access denied for user 'root'@'localhost'
```

解决方案：
- 检查用户名和密码是否正确
- 检查 MySQL 服务是否运行
- 检查 localhost 是否可访问

### Q4：端口 3306 已被占用

```powershell
# 查看占用 3306 端口的进程
netstat -ano | findstr 3306

# 修改 MySQL 端口（编辑 my.ini）
[mysqld]
port = 3307

# 重启 MySQL 服务
net stop MySQL80
net start MySQL80
```

---

## 下载链接汇总

| 工具 | 链接 | 说明 |
|------|------|------|
| **MySQL Server 8.0** | https://dev.mysql.com/downloads/mysql/ | 社区版（免费） |
| **MySQL Workbench** | https://dev.mysql.com/downloads/workbench/ | 图形化管理工具 |
| **MySQL Shell** | https://dev.mysql.com/downloads/shell/ | 命令行工具 |
| **MySQL Connector/Python** | https://dev.mysql.com/downloads/connector/python/ | Python 驱动 |

---

## 推荐资源

### 官方文档
- **MySQL 参考手册**：https://dev.mysql.com/doc/refman/en/
- **MySQL 教程**：https://dev.mysql.com/doc/mysql-tutorial/en/

### 在线学习
- **W3School MySQL 教程**：https://www.w3schools.com/mysql/
- **菜鸟教程 MySQL**：https://www.runoob.com/mysql/mysql-tutorial.html

### 可视化工具
- **MySQL Workbench**（官方，免费）
- **DBeaver**（开源，功能强大）
- **Navicat**（付费，但很流行）

---

## 快速开始清单

- [ ] 下载 MySQL Community Server 8.0
- [ ] 运行安装程序并完成配置
- [ ] 记住设置的密码
- [ ] 使用 `mysql -u root -p` 测试连接
- [ ] 创建项目数据库：`CREATE DATABASE bilibili;`
- [ ] 修改 `backend/app.py` 中的数据库连接字符串
- [ ] 安装 Python 依赖：`pip install pymysql sqlalchemy`
- [ ] 运行项目并验证数据库连接

---

**祝你安装顺利！有任何问题欢迎提问。** 🎉
