#!/usr/bin/env python3
import requests
import json

# 测试API端点
base_url = 'http://localhost:5000/api'

print('=' * 60)
print('🧪 API 端点测试')
print('=' * 60)

# 1. 健康检查
print('\n1️⃣ 健康检查')
response = requests.get(f'{base_url}/health')
print(f'   状态: {response.status_code}')
print(f'   数据: {response.json()}')

# 2. 获取统计信息
print('\n2️⃣ 统计信息')
response = requests.get(f'{base_url}/statistics')
data = response.json()
if response.status_code == 200:
    print(f'   总视频数: {data["data"]["total_videos"]}')
    print(f'   总作者数: {data["data"]["total_authors"]}')
    print(f'   总播放量: {data["data"]["total_views"]:,}')
    print(f'   最受欢迎视频:')
    for v in data['data']['top_videos'][:3]:
        print(f'      - {v["title"][:40]}... ({v["view_count"]:,} 次播放)')

# 3. 获取视频列表
print('\n3️⃣ 视频列表 (前5个)')
response = requests.get(f'{base_url}/videos?page=1&per_page=5')
data = response.json()
if response.status_code == 200:
    for v in data['data']['items']:
        print(f'   📺 {v["title"][:45]}')
        print(f'      BV号: {v["bv_id"]} | 👁️: {v["view_count"]:,} | 👍: {v["like_count"]:,}')

# 4. 获取作者列表
print('\n4️⃣ 作者列表')
response = requests.get(f'{base_url}/authors')
data = response.json()
if response.status_code == 200:
    for a in data['data']['items']:
        print(f'   👤 {a["nickname"]} (ID: {a["user_id"]})')
        print(f'      粉丝: {a["followers"]:,} | 视频数: {a["video_count"]}')

print('\n' + '=' * 60)
print('✅ API 测试完成!')
print('=' * 60)
