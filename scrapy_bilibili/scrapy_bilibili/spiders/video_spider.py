import scrapy
import json
import re
from datetime import datetime
from scrapy_bilibili.items import VideoItem, AuthorItem


class VideoSpider(scrapy.Spider):
    """
    B站视频爬虫
    爬取视频列表和视频详情信息
    """
    name = 'video_spider'
    allowed_domains = ['bilibili.com', 'api.bilibili.com']
    start_urls = []

    def __init__(self, *args, **kwargs):
        super(VideoSpider, self).__init__(*args, **kwargs)
        # 可以通过命令行参数指定搜索关键词或视频列表页面
        self.search_keyword = kwargs.get('keyword', 'Python')
        self.start_urls = [f'https://search.bilibili.com/all?keyword={self.search_keyword}']

    def parse(self, response):
        """
        解析搜索结果页面
        提取视频链接，跟进到视频详情页
        """
        # 从JSON数据中提取视频信息（B站使用XHR请求返回JSON）
        # 这里是一个基础示例，实际需要根据当前B站页面结构调整
        
        video_links = response.css('a.result-item::attr(href)').getall()
        
        for link in video_links:
            if 'video' in link or 'BV' in link:
                yield scrapy.Request(
                    url=response.urljoin(link),
                    callback=self.parse_video_detail,
                    meta={'dont_filter': False}
                )
        
        # 处理分页
        next_page = response.css('a.next::attr(href)').get()
        if next_page:
            yield scrapy.Request(
                url=response.urljoin(next_page),
                callback=self.parse,
                meta={'dont_filter': False}
            )

    def parse_video_detail(self, response):
        """
        解析视频详情页面
        提取视频信息和UP主信息
        """
        try:
            # 从页面HTML中提取视频信息
            # 注意：B站页面结构经常变化，需要根据实际调整选择器
            
            video_item = VideoItem()
            
            # 提取BV号（从URL或页面内容）
            bv_id = self.extract_bv_id(response.url)
            video_item['bv_id'] = bv_id
            
            # 提取视频标题
            video_item['title'] = response.css('h1.video-title::text').get() or 'Unknown'
            
            # 提取视频描述
            video_item['description'] = response.css('div.video-desc::text').get() or ''
            
            # 提取视频统计数据（可能在JavaScript中，需要通过API调用）
            video_item['view_count'] = self.extract_number(
                response.css('div.view::text').get() or '0'
            )
            video_item['like_count'] = self.extract_number(
                response.css('div.like::text').get() or '0'
            )
            video_item['comment_count'] = self.extract_number(
                response.css('div.comment::text').get() or '0'
            )
            
            # 提取UP主信息
            author_id = response.css('a.up-name::attr(data-uid)').get()
            video_item['author_id'] = author_id
            video_item['author_name'] = response.css('a.up-name::text').get() or 'Unknown'
            
            # 提取上传时间
            upload_date_str = response.css('span.pubdate::text').get() or ''
            video_item['upload_date'] = self.parse_date(upload_date_str)
            
            video_item['crawl_time'] = datetime.now()
            video_item['url'] = response.url
            
            yield video_item
            
            # 如果有UP主信息，也可以跟进爬取UP主详细页
            if author_id:
                author_url = f'https://space.bilibili.com/{author_id}'
                yield scrapy.Request(
                    url=author_url,
                    callback=self.parse_author_detail,
                    meta={'author_id': author_id}
                )
                
        except Exception as e:
            self.logger.error(f'Error parsing video detail: {str(e)}, URL: {response.url}')

    def parse_author_detail(self, response):
        """
        解析UP主详情页面
        """
        try:
            author_item = AuthorItem()
            
            author_id = response.meta.get('author_id')
            author_item['user_id'] = author_id
            
            # 提取UP主昵称
            author_item['nickname'] = response.css('h1.h-name::text').get() or 'Unknown'
            
            # 提取粉丝数
            author_item['followers'] = self.extract_number(
                response.css('span.follower-count::text').get() or '0'
            )
            
            # 提取个人简介
            author_item['description'] = response.css('div.user-desc::text').get() or ''
            
            author_item['crawl_time'] = datetime.now()
            author_item['url'] = response.url
            
            yield author_item
            
        except Exception as e:
            self.logger.error(f'Error parsing author detail: {str(e)}, URL: {response.url}')

    @staticmethod
    def extract_bv_id(url):
        """从URL中提取BV号"""
        match = re.search(r'BV[0-9A-Za-z]+', url)
        if match:
            return match.group()
        return None

    @staticmethod
    def extract_number(text):
        """从文本中提取数字"""
        if not text:
            return 0
        # 移除"万"、"亿"等单位并转换
        text = text.strip()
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
            match = re.search(r'\d+', text)
            if match:
                return int(match.group())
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
