"""
SQLAlchemy ORM models for Bilibili database
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Video(Base):
    """视频表模型"""
    __tablename__ = 'videos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    bv_id = Column(String(20), unique=True, nullable=False, index=True)
    av_id = Column(Integer)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    duration = Column(Integer)  # 视频时长（秒）
    
    # 统计数据
    view_count = Column(Integer, default=0)  # 播放量
    like_count = Column(Integer, default=0)  # 点赞数
    comment_count = Column(Integer, default=0)  # 评论数
    coin_count = Column(Integer, default=0)  # 投币数
    favorite_count = Column(Integer, default=0)  # 收藏数
    share_count = Column(Integer, default=0)  # 分享数
    
    # 时间信息
    upload_date = Column(DateTime)  # 上传时间
    crawl_time = Column(DateTime, default=datetime.now)  # 爬取时间
    
    # 作者信息关联
    author_id = Column(Integer, ForeignKey('authors.user_id'))
    author_name = Column(String(100))
    
    # 其他信息
    tags = Column(Text)  # 标签（JSON或逗号分隔）
    category = Column(String(50))  # 分类
    url = Column(String(255))  # 视频链接
    
    # 关系
    author = relationship('Author', back_populates='videos')
    
    def __repr__(self):
        return f"<Video(bv_id='{self.bv_id}', title='{self.title}')>"


class Author(Base):
    """作者/UP主表模型"""
    __tablename__ = 'authors'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, unique=True, nullable=False, index=True)
    nickname = Column(String(100), nullable=False)
    avatar_url = Column(String(255))
    
    # 统计数据
    followers = Column(Integer, default=0)  # 粉丝数
    following = Column(Integer, default=0)  # 关注数
    video_count = Column(Integer, default=0)  # 视频数
    
    # 用户信息
    description = Column(Text)  # 个人简介
    region = Column(String(50))  # 地区
    gender = Column(String(10))  # 性别
    
    # 时间信息
    created_date = Column(DateTime)  # 账号创建时间
    crawl_time = Column(DateTime, default=datetime.now)  # 爬取时间
    
    # 认证信息
    verified = Column(Boolean, default=False)  # 是否认证
    verification_type = Column(String(50))  # 认证类型
    live_room_id = Column(Integer)  # 直播间ID
    url = Column(String(255))  # 用户链接
    
    # 关系
    videos = relationship('Video', back_populates='author')
    
    def __repr__(self):
        return f"<Author(user_id={self.user_id}, nickname='{self.nickname}')>"


def create_database(database_url='mysql+pymysql://root:@localhost:3306/bilibili'):
    """
    创建数据库表
    
    Args:
        database_url: SQLAlchemy数据库连接URL
    
    Example:
        create_database('mysql+pymysql://root:password@localhost:3306/bilibili')
    """
    engine = create_engine(database_url, echo=True)
    Base.metadata.create_all(engine)
    print('Database tables created successfully!')
    return engine


if __name__ == '__main__':
    # 测试用：直接运行此文件来创建数据库表
    database_url = 'mysql+pymysql://root:@localhost:3306/bilibili'
    create_database(database_url)
