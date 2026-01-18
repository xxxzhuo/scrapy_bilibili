# Define here the models for middleware
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/middleware.html

from scrapy import signals
from scrapy.downloadermiddlewares.useragent import UserAgentMiddleware
from scrapy.utils.python import to_bytes
import random
import logging


class CustomDownloadMiddleware:
    """
    自定义下载中间件
    用于处理特殊的请求/响应逻辑
    """

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_request(self, request, spider):
        # Called for each request that goes through the downloader
        # middleware, before it is scheduled for download by the
        # downloader.

        # By default don't filter anything
        return None

    def process_response(self, request, response, spider):
        # Called with the response returned from the downloader.

        # Must either:
        # - return a Response object
        # - return a Request object
        # - or raise IgnoreRequest: process_exception() below will be called
        return response

    def process_exception(self, request, exception, spider):
        # Called when a download handler or a process_request
        # (from other downloader middleware) raises an exception.

        # Must either:
        # - return None: continue processing this exception
        # - return a Response object: stops process_exception() chain
        # - return a Request object: stops process_exception() chain
        pass

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)


class RandomUserAgentMiddleware(UserAgentMiddleware):
    """
    随机用户代理中间件
    从settings中的USER_AGENT_LIST列表中随机选择用户代理
    """

    def __init__(self, user_agent='Scrapy'):
        super(RandomUserAgentMiddleware, self).__init__(user_agent)
        self.logger = logging.getLogger(self.__class__.__name__)

    @classmethod
    def from_crawler(cls, crawler):
        return cls(user_agent=crawler.settings.get('USER_AGENT'))

    def process_request(self, request, spider):
        user_agent_list = spider.crawler.settings.get('USER_AGENT_LIST', [])
        if user_agent_list:
            request.headers.setdefault(
                'User-Agent',
                random.choice(user_agent_list)
            )


class CustomSpiderMiddleware:
    """
    自定义爬虫中间件
    用于处理特殊的爬虫逻辑
    """

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        # Called for each response that goes through the spider
        # middleware and into a spider. Should return `None` or raise
        # an exception.
        return None

    def process_spider_output(self, response, result, spider):
        # Called with the results returned from the Spider, after
        # it has processed the response. Must return an iterable
        # of Request, dict or Item objects.
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        # Called when a spider or process_spider_input() method
        # (from other spider middleware) raises an exception.

        # Should return either `None` or an iterable of Request, dict
        # or Item objects.
        pass

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)
