import scrapy
from datetime import datetime
import re
from scrapy_bilibili.items import AuthorItem


class AuthorSpider(scrapy.Spider):
    """
    B站UP主爬虫
    爬取UP主详情信息
    """
    name = 'author_spider'
    allowed_domains = ['bilibili.com', 'api.bilibili.com']
    start_urls = []

    def __init__(self, *args, **kwargs):
        super(AuthorSpider, self).__init__(*args, **kwargs)
        # 通过命令行参数指定UP主用户ID
        # scrapy crawl author_spider -a user_ids=123456,234567
        self.user_ids = kwargs.get('user_ids', '').split(',') if kwargs.get('user_ids') else []

    def start_requests(self):
        """
        生成初始请求
        """
        if self.user_ids:
            for user_id in self.user_ids:
                if user_id.strip():
                    url = f'https://space.bilibili.com/{user_id.strip()}'
                    yield scrapy.Request(
                        url=url,
                        callback=self.parse,
                        meta={'user_id': user_id.strip()}
                    )
        else:
            # 如果没有指定user_ids，从其他来源获取（例如已爬取的视频）
            self.logger.warning('No user_ids provided. Please run with -a user_ids=123,456')

    def parse(self, response):
        """
        解析UP主主页
        提取UP主详细信息
        """
        try:
            user_id = response.meta.get('user_id') or self.extract_user_id(response.url)
            
            author_item = AuthorItem()
            author_item['user_id'] = user_id
            
            # 提取UP主昵称
            author_item['nickname'] = response.css('h1.h-name::text, span.name::text').get() or 'Unknown'
            
            # 提取头像URL
            author_item['avatar_url'] = response.css('img.h-avatar::attr(src)').get() or ''
            
            # 提取粉丝数（可能需要通过API获取）
            followers_text = response.css('div.follow-item:contains("粉丝") span.count::text').get() or '0'
            author_item['followers'] = self.extract_number(followers_text)
            
            # 提取关注数
            following_text = response.css('div.follow-item:contains("关注") span.count::text').get() or '0'
            author_item['following'] = self.extract_number(following_text)
            
            # 提取视频数
            video_count_text = response.css('div.follow-item:contains("视频") span.count::text').get() or '0'
            author_item['video_count'] = self.extract_number(video_count_text)
            
            # 提取个人简介
            author_item['description'] = response.css('div.user-desc::text').get() or ''
            
            # 提取地区
            author_item['region'] = response.css('span.region::text').get() or ''
            
            # 提取性别
            author_item['gender'] = response.css('span.gender::text').get() or 'Unknown'
            
            # 提取账号创建时间
            created_date_str = response.css('span.created-date::text').get() or ''
            author_item['created_date'] = self.parse_date(created_date_str)
            
            # 提取认证信息
            author_item['verified'] = bool(response.css('span.verify-icon').get())
            author_item['verification_type'] = response.css('span.verify-type::text').get() or ''
            
            # 提取直播间ID
            author_item['live_room_id'] = response.css('a.live-link::attr(data-room-id)').get()
            
            author_item['crawl_time'] = datetime.now()
            author_item['url'] = response.url
            
            yield author_item
            
            # 可选：继续爬取该UP主的最近视频
            # yield scrapy.Request(
            #     url=f'https://space.bilibili.com/{user_id}/video',
            #     callback=self.parse_author_videos,
            #     meta={'user_id': user_id}
            # )
            
        except Exception as e:
            self.logger.error(f'Error parsing author page: {str(e)}, URL: {response.url}')

    def parse_author_videos(self, response):
        """
        解析UP主视频列表页面
        可选方法，用于爬取UP主最近的视频
        """
        try:
            user_id = response.meta.get('user_id')
            
            # 提取视频链接
            video_links = response.css('a.title::attr(href)').getall()
            
            for link in video_links:
                yield scrapy.Request(
                    url=response.urljoin(link),
                    callback=self.parse_video_from_author,
                    meta={'user_id': user_id}
                )
            
            # 处理分页
            next_page = response.css('a.next::attr(href)').get()
            if next_page:
                yield scrapy.Request(
                    url=response.urljoin(next_page),
                    callback=self.parse_author_videos,
                    meta={'user_id': user_id}
                )
                
        except Exception as e:
            self.logger.error(f'Error parsing author videos: {str(e)}')

    def parse_video_from_author(self, response):
        """
        从UP主视频列表页面解析视频详情
        """
        # 可以在这里导入VideoItem并处理
        self.logger.info(f'Parsing video: {response.url}')

    @staticmethod
    def extract_user_id(url):
        """从URL中提取用户ID"""
        match = re.search(r'space\.bilibili\.com/(\d+)', url)
        if match:
            return match.group(1)
        return None

    @staticmethod
    def extract_number(text):
        """从文本中提取数字"""
        if not text:
            return 0
        text = text.strip()
        
        # 处理带单位的数字
        if '亿' in text:
            try:
                return int(float(text.replace('亿', '')) * 100000000)
            except:
                return 0
        elif '万' in text:
            try:
                return int(float(text.replace('万', '')) * 10000)
            except:
                return 0
        else:
            match = re.search(r'[\d.]+', text)
            if match:
                try:
                    return int(float(match.group()))
                except:
                    return 0
            return 0

    @staticmethod
    def parse_date(date_str):
        """解析日期字符串"""
        if not date_str:
            return None
        try:
            # 可能的格式：2024-01-15、2024年1月15日 等
            return datetime.strptime(date_str.strip(), '%Y-%m-%d')
        except:
            try:
                return datetime.strptime(date_str.strip(), '%Y年%m月%d日')
            except:
                return datetime.now()
