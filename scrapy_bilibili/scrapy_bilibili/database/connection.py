"""
MySQL数据库连接管理
"""

import pymysql
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)


class MySQLConnection:
    """
    MySQL数据库连接管理器
    """
    
    def __init__(self, host='localhost', port=3306, user='root', password='', 
                 database='bilibili', charset='utf8mb4'):
        """
        初始化数据库连接参数
        
        Args:
            host: MySQL主机地址
            port: MySQL端口
            user: 用户名
            password: 密码
            database: 数据库名
            charset: 字符集
        """
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.charset = charset
        self.connection = None
    
    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset=self.charset,
                cursorclass=pymysql.cursors.DictCursor
            )
            logger.info(f'Successfully connected to MySQL: {self.database}')
            return self.connection
        except Exception as e:
            logger.error(f'Failed to connect to MySQL: {str(e)}')
            raise
    
    def disconnect(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            logger.info('MySQL connection closed')
    
    @contextmanager
    def get_cursor(self):
        """
        获取数据库游标（上下文管理器）
        
        Usage:
            with db.get_cursor() as cursor:
                cursor.execute('SELECT * FROM videos')
        """
        cursor = self.connection.cursor()
        try:
            yield cursor
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()


def create_connection(settings):
    """
    从Scrapy settings创建数据库连接
    
    Args:
        settings: Scrapy settings object
    
    Returns:
        MySQLConnection instance
    """
    return MySQLConnection(
        host=settings.get('MYSQL_HOST', 'localhost'),
        port=settings.get('MYSQL_PORT', 3306),
        user=settings.get('MYSQL_USER', 'root'),
        password=settings.get('MYSQL_PASSWORD', ''),
        database=settings.get('MYSQL_DATABASE', 'bilibili'),
        charset=settings.get('MYSQL_CHARSET', 'utf8mb4')
    )
