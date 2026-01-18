#!/usr/bin/env python3
"""
Bilibili真实数据爬取脚本
使用B站API直接获取视频和作者数据
"""

import requests
import json
import time
import sys
import random
from datetime import datetime
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from scrapy_bilibili.database.models import Base, Video, Author
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 创建数据库连接和表
database_url = 'sqlite:///bilibili.db'
engine = create_engine(database_url, echo=False)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

class BilibiliDataCrawler:
    """B站数据爬虫"""
    
    def __init__(self):
        self.session = Session()
        self.base_url = 'https://api.bilibili.com/x'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://www.bilibili.com/',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        self.delay = 2  # 请求延迟（秒）
        self.request_session = requests.Session()
        self.request_session.headers.update(self.headers)
    
    def _get_with_retry(self, url, params=None, max_retries=3):
        """
        带重试的请求方法
        
        Args:
            url: 请求URL
            params: 查询参数
            max_retries: 最大重试次数
        """
        for attempt in range(max_retries):
            try:
                # 随机延迟 2-4 秒
                delay = random.uniform(2, 4)
                time.sleep(delay)
                
                response = self.request_session.get(url, params=params, timeout=10)
                response.raise_for_status()
                return response
            except requests.exceptions.ConnectionError as e:
                if attempt < max_retries - 1:
                    print(f"  ⚠️  连接错误，{3 ** (attempt + 1)} 秒后重试...")
                    time.sleep(3 ** (attempt + 1))
                else:
                    raise
            except requests.exceptions.HTTPError as e:
                if response.status_code == 412:
                    print(f"  ⚠️  412 错误，等待后重试...")
                    time.sleep(5)
                elif attempt < max_retries - 1:
                    print(f"  ⚠️  HTTP {response.status_code}，重试...")
                    time.sleep(2)
                else:
                    raise
        return None
    
    def search_videos(self, keyword: str, page: int = 1, pagesize: int = 20):
        """
        搜索视频
        
        Args:
            keyword: 搜索关键词
            page: 页码
            pagesize: 每页数量
        """
        try:
            url = f'{self.base_url}/web-interface/search/type'
            params = {
                'search_type': 'video',
                'keyword': keyword,
                'page': page,
                'pagesize': pagesize,
                'duration': 0,
                'order': 'click',
                'tids': 0,
                'time': 0,
                'dm_img_list': [],
                'dm_img_str': '',
                'dm_cover_img_str': '',
                'platform': 'web',
                'highlight': 1
            }
            
            response = self._get_with_retry(url, params=params)
            if response is None:
                return []
                
            data = response.json()
            
            if data['code'] != 0:
                print(f"❌ API错误: {data.get('message', '未知错误')}")
                return []
            
            videos = []
            if data.get('data') and data['data'].get('result'):
                for item in data['data']['result']:
                    video_info = {
                        'bv_id': item.get('bvid', ''),
                        'title': item.get('title', '').replace('<em class="keyword">', '').replace('</em>', ''),
                        'description': item.get('description', ''),
                        'author_name': item.get('author', ''),
                        'view_count': item.get('play', 0),
                        'like_count': item.get('like', 0),
                        'comment_count': item.get('review', 0),
                        'duration': item.get('duration', 0),
                        'upload_date': datetime.fromtimestamp(item.get('pubdate', 0)) if item.get('pubdate') else None,
                        'url': f"https://www.bilibili.com/video/{item.get('bvid', '')}"
                    }
                    videos.append(video_info)
            
            return videos
            
        except Exception as e:
            print(f"❌ 搜索视频失败: {str(e)}")
            return []
    
    def get_video_detail(self, bv_id: str):
        """
        获取视频详情
        
        Args:
            bv_id: 视频BV号
        """
        try:
            url = f'{self.base_url}/web-interface/view'
            params = {'bvid': bv_id}
            
            response = self._get_with_retry(url, params=params)
            if response is None:
                return None
                
            data = response.json()
            
            if data['code'] != 0:
                return None
            
            info = data['data']
            return {
                'bv_id': info.get('bvid', ''),
                'av_id': info.get('aid', 0),
                'title': info.get('title', ''),
                'description': info.get('desc', ''),
                'author_id': info.get('owner', {}).get('mid', 0),
                'author_name': info.get('owner', {}).get('name', ''),
                'duration': info.get('duration', 0),
                'view_count': info.get('stat', {}).get('view', 0),
                'like_count': info.get('stat', {}).get('like', 0),
                'comment_count': info.get('stat', {}).get('reply', 0),
                'coin_count': info.get('stat', {}).get('coin', 0),
                'favorite_count': info.get('stat', {}).get('favorite', 0),
                'share_count': info.get('stat', {}).get('share', 0),
                'upload_date': datetime.fromtimestamp(info.get('pubdate', 0)) if info.get('pubdate') else None,
                'category': info.get('tname', ''),
                'url': f"https://www.bilibili.com/video/{bv_id}"
            }
            
        except Exception as e:
            print(f"❌ 获取视频详情失败: {str(e)}")
            return None
    
    def get_user_info(self, user_id: int):
        """
        获取用户（UP主）信息
        
        Args:
            user_id: 用户ID
        """
        try:
            url = f'{self.base_url}/space/acc/info'
            params = {'mid': user_id}
            
            response = self._get_with_retry(url, params=params)
            if response is None:
                return None
                
            data = response.json()
            
            if data['code'] != 0:
                return None
            
            info = data['data']
            return {
                'user_id': info.get('mid', 0),
                'nickname': info.get('name', ''),
                'avatar_url': info.get('face', ''),
                'followers': info.get('follower', 0),
                'description': info.get('sign', ''),
                'verified': info.get('official', {}).get('type', 0) > 0,
                'verification_type': info.get('official', {}).get('desc', ''),
                'region': info.get('place', ''),
                'gender': info.get('sex', ''),
                'created_date': datetime.fromtimestamp(info.get('jointime', 0)) if info.get('jointime') else None,
                'url': f"https://space.bilibili.com/{user_id}"
            }
            
        except Exception as e:
            print(f"❌ 获取用户信息失败: {str(e)}")
            return None
    
    def save_video_to_db(self, video_data: dict):
        """
        将视频数据保存到数据库
        
        Args:
            video_data: 视频数据字典
        """
        try:
            # 检查是否已存在
            existing = self.session.query(Video).filter(
                Video.bv_id == video_data['bv_id']
            ).first()
            
            if existing:
                # 更新现有记录
                for key, value in video_data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
                existing.crawl_time = datetime.now()
            else:
                # 创建新记录
                video_data['crawl_time'] = datetime.now()
                video = Video(**video_data)
                self.session.add(video)
            
            self.session.commit()
            return True
            
        except Exception as e:
            self.session.rollback()
            print(f"❌ 保存视频数据失败: {str(e)}")
            return False
    
    def save_author_to_db(self, author_data: dict):
        """
        将作者数据保存到数据库
        
        Args:
            author_data: 作者数据字典
        """
        try:
            # 检查是否已存在
            existing = self.session.query(Author).filter(
                Author.user_id == author_data['user_id']
            ).first()
            
            if existing:
                # 更新现有记录
                for key, value in author_data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
                existing.crawl_time = datetime.now()
            else:
                # 创建新记录
                author_data['crawl_time'] = datetime.now()
                author = Author(**author_data)
                self.session.add(author)
            
            self.session.commit()
            return True
            
        except Exception as e:
            self.session.rollback()
            print(f"❌ 保存作者数据失败: {str(e)}")
            return False
    
    def crawl_videos_by_keyword(self, keyword: str, pages: int = 3):
        """
        按关键词爬取视频
        
        Args:
            keyword: 搜索关键词
            pages: 要爬取的页数
        """
        print(f"\n🔍 开始搜索关键词: '{keyword}'")
        print("=" * 60)
        
        video_count = 0
        author_ids = set()
        
        for page in range(1, pages + 1):
            print(f"\n📄 爬取第 {page} 页...")
            
            videos = self.search_videos(keyword, page=page, pagesize=20)
            
            if not videos:
                print(f"❌ 第 {page} 页没有获取到数据")
                break
            
            for video in videos:
                print(f"  📺 {video['title'][:50]}...", end=' ')
                
                # 获取视频详情
                detail = self.get_video_detail(video['bv_id'])
                if detail:
                    video.update(detail)
                    
                    # 保存到数据库
                    if self.save_video_to_db(video):
                        print("✅")
                        video_count += 1
                        
                        # 记录作者ID
                        if video.get('author_id'):
                            author_ids.add(video['author_id'])
                    else:
                        print("❌")
                else:
                    print("⚠️ 获取详情失败")
            
            # 请求延迟
            if page < pages:
                print(f"⏳ 延迟 {self.delay} 秒...")
                time.sleep(self.delay)
        
        print(f"\n✅ 成功爬取 {video_count} 个视频")
        
        # 爬取作者信息
        print(f"\n👥 爬取 {len(author_ids)} 个作者信息...")
        print("=" * 60)
        
        author_count = 0
        for author_id in list(author_ids)[:10]:  # 限制爬取10个作者
            print(f"  获取用户ID {author_id}...", end=' ')
            
            author_info = self.get_user_info(author_id)
            if author_info and self.save_author_to_db(author_info):
                print("✅")
                author_count += 1
            else:
                print("❌")
            
            time.sleep(self.delay)
        
        print(f"\n✅ 成功爬取 {author_count} 个作者")
        
        return video_count, author_count


def main():
    """主函数"""
    print("╔════════════════════════════════════════════════════════════╗")
    print("║         Bilibili 真实数据爬取工具                           ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    crawler = BilibiliDataCrawler()
    
    # 爬取多个关键词的视频
    keywords = ['Python', 'Vue3', '机器学习']
    
    total_videos = 0
    total_authors = 0
    
    for keyword in keywords:
        videos, authors = crawler.crawl_videos_by_keyword(keyword, pages=2)
        total_videos += videos
        total_authors += authors
    
    print("\n" + "=" * 60)
    print(f"🎉 爬取完成!")
    print(f"✅ 总共获取 {total_videos} 个视频")
    print(f"✅ 总共获取 {total_authors} 个作者")
    print("=" * 60)
    print(f"\n📍 数据已保存到: bilibili.db")
    print(f"🌐 访问前端查看: http://localhost:5173")


if __name__ == '__main__':
    main()
