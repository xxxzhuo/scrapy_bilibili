"""
Flask API - 为前端提供数据接口
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os
from datetime import datetime

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from scrapy_bilibili.database.models import Base, Video, Author

app = Flask(__name__)
CORS(app)  # 启用CORS支持跨域请求

# 数据库配置 - 使用项目根目录的数据库
import os
db_path = os.path.join(os.path.dirname(__file__), '..', 'bilibili.db')
DATABASE_URL = f'sqlite:///{db_path}'
engine = create_engine(DATABASE_URL, echo=False)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)


def get_db_session():
    """获取数据库会话"""
    return Session()


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'message': 'API服务正常运行',
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/videos', methods=['GET'])
def get_videos():
    """获取所有视频信息"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '', type=str)
        
        session = get_db_session()
        
        # 构建查询
        query = session.query(Video)
        
        # 搜索过滤
        if search:
            query = query.filter(
                Video.title.ilike(f'%{search}%') |
                Video.description.ilike(f'%{search}%')
            )
        
        # 总数
        total = query.count()
        
        # 分页
        videos = query.order_by(Video.crawl_time.desc()).offset(
            (page - 1) * per_page
        ).limit(per_page).all()
        
        # 序列化数据
        data = [
            {
                'id': v.id,
                'bv_id': v.bv_id,
                'title': v.title,
                'description': v.description[:100] if v.description else '',
                'view_count': v.view_count or 0,
                'like_count': v.like_count or 0,
                'comment_count': v.comment_count or 0,
                'author_id': v.author_id,
                'author_name': v.author_name,
                'duration': v.duration or 0,
                'upload_date': v.upload_date.isoformat() if v.upload_date else None,
                'crawl_time': v.crawl_time.isoformat() if v.crawl_time else None,
                'url': v.url
            }
            for v in videos
        ]
        
        session.close()
        
        return jsonify({
            'status': 'success',
            'data': data,
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/videos/<int:video_id>', methods=['GET'])
def get_video_detail(video_id):
    """获取单个视频详情"""
    try:
        session = get_db_session()
        video = session.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            return jsonify({
                'status': 'error',
                'message': '视频不存在'
            }), 404
        
        data = {
            'id': video.id,
            'bv_id': video.bv_id,
            'av_id': video.av_id,
            'title': video.title,
            'description': video.description,
            'view_count': video.view_count or 0,
            'like_count': video.like_count or 0,
            'comment_count': video.comment_count or 0,
            'coin_count': video.coin_count or 0,
            'favorite_count': video.favorite_count or 0,
            'share_count': video.share_count or 0,
            'author_id': video.author_id,
            'author_name': video.author_name,
            'duration': video.duration or 0,
            'category': video.category,
            'tags': video.tags,
            'upload_date': video.upload_date.isoformat() if video.upload_date else None,
            'crawl_time': video.crawl_time.isoformat() if video.crawl_time else None,
            'url': video.url
        }
        
        session.close()
        
        return jsonify({
            'status': 'success',
            'data': data
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/authors', methods=['GET'])
def get_authors():
    """获取所有作者信息"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '', type=str)
        
        session = get_db_session()
        
        # 构建查询
        query = session.query(Author)
        
        # 搜索过滤
        if search:
            query = query.filter(
                Author.nickname.ilike(f'%{search}%') |
                Author.description.ilike(f'%{search}%')
            )
        
        # 总数
        total = query.count()
        
        # 分页
        authors = query.order_by(Author.followers.desc()).offset(
            (page - 1) * per_page
        ).limit(per_page).all()
        
        # 序列化数据
        data = [
            {
                'id': a.id,
                'user_id': a.user_id,
                'nickname': a.nickname,
                'avatar_url': a.avatar_url,
                'followers': a.followers or 0,
                'following': a.following or 0,
                'video_count': a.video_count or 0,
                'description': a.description[:100] if a.description else '',
                'verified': a.verified,
                'verification_type': a.verification_type,
                'region': a.region,
                'gender': a.gender,
                'created_date': a.created_date.isoformat() if a.created_date else None,
                'crawl_time': a.crawl_time.isoformat() if a.crawl_time else None,
                'url': a.url
            }
            for a in authors
        ]
        
        session.close()
        
        return jsonify({
            'status': 'success',
            'data': data,
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/authors/<int:author_id>', methods=['GET'])
def get_author_detail(author_id):
    """获取单个作者详情及其视频"""
    try:
        session = get_db_session()
        author = session.query(Author).filter(Author.id == author_id).first()
        
        if not author:
            return jsonify({
                'status': 'error',
                'message': '作者不存在'
            }), 404
        
        # 获取该作者的视频
        videos = session.query(Video).filter(
            Video.author_id == author.user_id
        ).all()
        
        author_data = {
            'id': author.id,
            'user_id': author.user_id,
            'nickname': author.nickname,
            'avatar_url': author.avatar_url,
            'followers': author.followers or 0,
            'following': author.following or 0,
            'video_count': author.video_count or 0,
            'description': author.description,
            'region': author.region,
            'gender': author.gender,
            'verified': author.verified,
            'verification_type': author.verification_type,
            'live_room_id': author.live_room_id,
            'created_date': author.created_date.isoformat() if author.created_date else None,
            'crawl_time': author.crawl_time.isoformat() if author.crawl_time else None,
            'url': author.url,
            'videos': [
                {
                    'id': v.id,
                    'bv_id': v.bv_id,
                    'title': v.title,
                    'view_count': v.view_count or 0,
                    'like_count': v.like_count or 0,
                    'upload_date': v.upload_date.isoformat() if v.upload_date else None,
                    'url': v.url
                }
                for v in videos[:10]  # 只返回最近10个视频
            ]
        }
        
        session.close()
        
        return jsonify({
            'status': 'success',
            'data': author_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """获取统计信息"""
    try:
        session = get_db_session()
        
        # 统计数据
        total_videos = session.query(Video).count()
        total_authors = session.query(Author).count()
        
        # 播放量统计
        video_stats = session.query(Video).all()
        total_views = sum([v.view_count or 0 for v in video_stats])
        total_likes = sum([v.like_count or 0 for v in video_stats])
        
        # 粉丝最多的作者
        top_authors = session.query(Author).order_by(
            Author.followers.desc()
        ).limit(5).all()
        
        # 播放量最高的视频
        top_videos = session.query(Video).order_by(
            Video.view_count.desc()
        ).limit(5).all()
        
        stats_data = {
            'total_videos': total_videos,
            'total_authors': total_authors,
            'total_views': total_views,
            'total_likes': total_likes,
            'top_authors': [
                {
                    'nickname': a.nickname,
                    'followers': a.followers or 0,
                    'avatar_url': a.avatar_url
                }
                for a in top_authors
            ],
            'top_videos': [
                {
                    'title': v.title,
                    'view_count': v.view_count or 0,
                    'author_name': v.author_name,
                    'url': v.url
                }
                for v in top_videos
            ]
        }
        
        session.close()
        
        return jsonify({
            'status': 'success',
            'data': stats_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({
        'status': 'error',
        'message': '请求的资源不存在'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({
        'status': 'error',
        'message': '服务器内部错误'
    }), 500


if __name__ == '__main__':
    print("🚀 Flask API 服务启动...")
    print("📍 访问地址: http://localhost:5000")
    print("📖 API文档: http://localhost:5000/api/")
    print("")
    print("可用端点:")
    print("  GET  /api/health           - 健康检查")
    print("  GET  /api/videos           - 获取视频列表")
    print("  GET  /api/videos/<id>      - 获取视频详情")
    print("  GET  /api/authors          - 获取作者列表")
    print("  GET  /api/authors/<id>     - 获取作者详情")
    print("  GET  /api/statistics       - 获取统计信息")
    print("")
    
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
