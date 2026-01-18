# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class VideoItem(scrapy.Item):
    """B站视频信息Item"""
    # 视频基本信息
    bv_id = scrapy.Field()  # BV号，例如: BV1xx6YyY
    av_id = scrapy.Field()  # AV号
    title = scrapy.Field()  # 视频标题
    description = scrapy.Field()  # 视频简介/描述
    
    # 视频统计数据
    duration = scrapy.Field()  # 视频时长（秒）
    view_count = scrapy.Field()  # 播放量
    like_count = scrapy.Field()  # 点赞数
    comment_count = scrapy.Field()  # 评论数
    coin_count = scrapy.Field()  # 投币数
    favorite_count = scrapy.Field()  # 收藏数
    share_count = scrapy.Field()  # 分享数
    
    # 时间信息
    upload_date = scrapy.Field()  # 上传时间
    crawl_time = scrapy.Field()  # 爬取时间
    
    # 作者信息关联
    author_id = scrapy.Field()  # UP主用户ID
    author_name = scrapy.Field()  # UP主昵称
    
    # 其他信息
    tags = scrapy.Field()  # 视频标签（列表）
    category = scrapy.Field()  # 视频分类
    url = scrapy.Field()  # 视频链接


class AuthorItem(scrapy.Item):
    """B站UP主/作者信息Item"""
    # 用户基本信息
    user_id = scrapy.Field()  # 用户ID
    nickname = scrapy.Field()  # 昵称
    avatar_url = scrapy.Field()  # 头像URL
    
    # 用户统计数据
    followers = scrapy.Field()  # 粉丝数
    following = scrapy.Field()  # 关注数
    video_count = scrapy.Field()  # 视频数
    
    # 用户描述信息
    description = scrapy.Field()  # 个人简介
    region = scrapy.Field()  # 地区
    gender = scrapy.Field()  # 性别
    
    # 时间信息
    created_date = scrapy.Field()  # 账号创建时间
    crawl_time = scrapy.Field()  # 爬取时间
    
    # 其他信息
    verified = scrapy.Field()  # 是否认证
    verification_type = scrapy.Field()  # 认证类型
    live_room_id = scrapy.Field()  # 直播间ID
    url = scrapy.Field()  # 用户链接
