# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html

import pymysql
from datetime import datetime
import logging
from scrapy.exceptions import DropItem
from scrapy_bilibili.items import VideoItem, AuthorItem


class MySQLPipeline:
    """
    MySQL数据库存储管道
    负责将爬取的数据存储到MySQL数据库
    """
    
    def __init__(self, settings):
        """
        初始化数据库连接参数
        """
        self.host = settings.get('MYSQL_HOST', 'localhost')
        self.port = settings.get('MYSQL_PORT', 3306)
        self.user = settings.get('MYSQL_USER', 'root')
        self.password = settings.get('MYSQL_PASSWORD', '')
        self.database = settings.get('MYSQL_DATABASE', 'bilibili')
        self.charset = settings.get('MYSQL_CHARSET', 'utf8mb4')
        
        self.connection = None
        self.logger = logging.getLogger(self.__class__.__name__)

    @classmethod
    def from_crawler(cls, crawler):
        """
        从爬虫配置中获取设置
        """
        return cls(crawler.settings)

    def open_spider(self, spider):
        """
        爬虫打开时调用，建立数据库连接
        """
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
            self.logger.info(f'Successfully connected to MySQL database: {self.database}')
        except Exception as e:
            self.logger.error(f'Failed to connect to MySQL: {str(e)}')
            raise

    def close_spider(self, spider):
        """
        爬虫关闭时调用，关闭数据库连接
        """
        if self.connection:
            self.connection.close()
            self.logger.info('MySQL connection closed')

    def process_item(self, item, spider):
        """
        处理每个爬虫项
        """
        try:
            if isinstance(item, VideoItem):
                self._process_video_item(item)
            elif isinstance(item, AuthorItem):
                self._process_author_item(item)
            else:
                self.logger.warning(f'Unknown item type: {type(item)}')
            
            return item
            
        except Exception as e:
            self.logger.error(f'Error processing item: {str(e)}')
            raise DropItem(f'Failed to process item: {str(e)}')

    def _process_video_item(self, item):
        """
        处理VideoItem - 插入或更新视频表
        """
        cursor = self.connection.cursor()
        
        try:
            # 首先检查视频是否已存在（根据BV号）
            bv_id = item.get('bv_id')
            
            check_sql = 'SELECT id FROM videos WHERE bv_id = %s'
            cursor.execute(check_sql, (bv_id,))
            existing = cursor.fetchone()
            
            if existing:
                # 更新现有记录
                update_sql = '''
                    UPDATE videos SET
                        title = %s,
                        description = %s,
                        duration = %s,
                        view_count = %s,
                        like_count = %s,
                        comment_count = %s,
                        coin_count = %s,
                        favorite_count = %s,
                        share_count = %s,
                        upload_date = %s,
                        crawl_time = %s
                    WHERE bv_id = %s
                '''
                
                cursor.execute(update_sql, (
                    item.get('title'),
                    item.get('description'),
                    item.get('duration'),
                    item.get('view_count'),
                    item.get('like_count'),
                    item.get('comment_count'),
                    item.get('coin_count'),
                    item.get('favorite_count'),
                    item.get('share_count'),
                    item.get('upload_date'),
                    item.get('crawl_time'),
                    bv_id
                ))
                
                self.logger.info(f'Updated video: {bv_id}')
            else:
                # 插入新记录
                insert_sql = '''
                    INSERT INTO videos (
                        bv_id, av_id, title, description, duration,
                        view_count, like_count, comment_count, coin_count,
                        favorite_count, share_count, upload_date,
                        author_id, author_name, tags, category, url, crawl_time
                    ) VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s, %s, %s, %s
                    )
                '''
                
                cursor.execute(insert_sql, (
                    item.get('bv_id'),
                    item.get('av_id'),
                    item.get('title'),
                    item.get('description'),
                    item.get('duration'),
                    item.get('view_count'),
                    item.get('like_count'),
                    item.get('comment_count'),
                    item.get('coin_count'),
                    item.get('favorite_count'),
                    item.get('share_count'),
                    item.get('upload_date'),
                    item.get('author_id'),
                    item.get('author_name'),
                    ','.join(item.get('tags', [])) if item.get('tags') else '',
                    item.get('category'),
                    item.get('url'),
                    item.get('crawl_time')
                ))
                
                self.logger.info(f'Inserted new video: {item.get("bv_id")}')
            
            # 确保作者存在（如果提供了author_id）
            author_id = item.get('author_id')
            if author_id:
                self._ensure_author_exists(cursor, author_id, item.get('author_name'))
            
            self.connection.commit()
            
        except Exception as e:
            self.connection.rollback()
            self.logger.error(f'Error processing video item: {str(e)}')
            raise
        finally:
            cursor.close()

    def _process_author_item(self, item):
        """
        处理AuthorItem - 插入或更新作者表
        """
        cursor = self.connection.cursor()
        
        try:
            user_id = item.get('user_id')
            
            # 检查作者是否已存在
            check_sql = 'SELECT id FROM authors WHERE user_id = %s'
            cursor.execute(check_sql, (user_id,))
            existing = cursor.fetchone()
            
            if existing:
                # 更新现有作者记录
                update_sql = '''
                    UPDATE authors SET
                        nickname = %s,
                        avatar_url = %s,
                        followers = %s,
                        following = %s,
                        video_count = %s,
                        description = %s,
                        region = %s,
                        gender = %s,
                        created_date = %s,
                        verified = %s,
                        verification_type = %s,
                        live_room_id = %s,
                        crawl_time = %s
                    WHERE user_id = %s
                '''
                
                cursor.execute(update_sql, (
                    item.get('nickname'),
                    item.get('avatar_url'),
                    item.get('followers'),
                    item.get('following'),
                    item.get('video_count'),
                    item.get('description'),
                    item.get('region'),
                    item.get('gender'),
                    item.get('created_date'),
                    1 if item.get('verified') else 0,
                    item.get('verification_type'),
                    item.get('live_room_id'),
                    item.get('crawl_time'),
                    user_id
                ))
                
                self.logger.info(f'Updated author: {item.get("nickname")} (ID: {user_id})')
            else:
                # 插入新作者记录
                insert_sql = '''
                    INSERT INTO authors (
                        user_id, nickname, avatar_url, followers, following,
                        video_count, description, region, gender,
                        created_date, verified, verification_type,
                        live_room_id, url, crawl_time
                    ) VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s
                    )
                '''
                
                cursor.execute(insert_sql, (
                    user_id,
                    item.get('nickname'),
                    item.get('avatar_url'),
                    item.get('followers'),
                    item.get('following'),
                    item.get('video_count'),
                    item.get('description'),
                    item.get('region'),
                    item.get('gender'),
                    item.get('created_date'),
                    1 if item.get('verified') else 0,
                    item.get('verification_type'),
                    item.get('live_room_id'),
                    item.get('url'),
                    item.get('crawl_time')
                ))
                
                self.logger.info(f'Inserted new author: {item.get("nickname")} (ID: {user_id})')
            
            self.connection.commit()
            
        except Exception as e:
            self.connection.rollback()
            self.logger.error(f'Error processing author item: {str(e)}')
            raise
        finally:
            cursor.close()

    def _ensure_author_exists(self, cursor, author_id, author_name='Unknown'):
        """
        确保作者记录存在（如果不存在则创建占位符记录）
        防止外键约束违反
        """
        try:
            check_sql = 'SELECT id FROM authors WHERE user_id = %s'
            cursor.execute(check_sql, (author_id,))
            existing = cursor.fetchone()
            
            if not existing:
                insert_sql = '''
                    INSERT INTO authors (user_id, nickname, crawl_time)
                    VALUES (%s, %s, %s)
                '''
                cursor.execute(insert_sql, (author_id, author_name, datetime.now()))
                self.logger.debug(f'Created placeholder author record: ID={author_id}')
                
        except Exception as e:
            self.logger.warning(f'Error ensuring author exists: {str(e)}')
