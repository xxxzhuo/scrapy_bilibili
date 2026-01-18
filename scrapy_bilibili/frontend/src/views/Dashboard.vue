<template>
  <div class="min-h-screen bg-gray-50">
    <div class="max-w-6xl mx-auto px-4 py-8">
      <!-- 页面标题 -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-800">📊 数据仪表板</h1>
        <p class="text-gray-600 mt-2">Bilibili视频和作者数据统计概览</p>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="flex justify-center items-center h-96">
        <div class="text-center">
          <div class="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mb-4"></div>
          <p class="text-gray-600">加载中...</p>
        </div>
      </div>

      <!-- 错误状态 -->
      <div v-else-if="error" class="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
        <p class="text-red-700 font-bold">❌ 错误</p>
        <p class="text-red-600">{{ error }}</p>
        <button
          @click="loadStatistics"
          class="mt-2 bg-red-600 hover:bg-red-700 text-white font-bold py-2 px-4 rounded transition-colors"
        >
          重试
        </button>
      </div>

      <!-- 主内容 -->
      <div v-else>
        <!-- 关键数据卡片 -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <!-- 视频总数 -->
          <div class="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-600">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-gray-600 text-sm">视频总数</p>
                <p class="text-3xl font-bold text-blue-600 mt-2">{{ stats.total_videos }}</p>
              </div>
              <div class="text-5xl opacity-20">🎬</div>
            </div>
          </div>

          <!-- 作者总数 -->
          <div class="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-600">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-gray-600 text-sm">作者总数</p>
                <p class="text-3xl font-bold text-green-600 mt-2">{{ stats.total_authors }}</p>
              </div>
              <div class="text-5xl opacity-20">👥</div>
            </div>
          </div>

          <!-- 播放总数 -->
          <div class="bg-white rounded-lg shadow-md p-6 border-l-4 border-purple-600">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-gray-600 text-sm">播放总数</p>
                <p class="text-3xl font-bold text-purple-600 mt-2">{{ formatNumber(stats.total_views) }}</p>
              </div>
              <div class="text-5xl opacity-20">▶️</div>
            </div>
          </div>

          <!-- 点赞总数 -->
          <div class="bg-white rounded-lg shadow-md p-6 border-l-4 border-pink-600">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-gray-600 text-sm">点赞总数</p>
                <p class="text-3xl font-bold text-pink-600 mt-2">{{ formatNumber(stats.total_likes) }}</p>
              </div>
              <div class="text-5xl opacity-20">👍</div>
            </div>
          </div>
        </div>

        <!-- 排行榜 -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <!-- 粉丝最多的作者 -->
          <div class="bg-white rounded-lg shadow-md overflow-hidden">
            <div class="bg-gradient-to-r from-blue-500 to-blue-600 px-6 py-4 text-white">
              <h3 class="text-lg font-bold">👑 粉丝最多的作者</h3>
            </div>
            <div v-if="stats.top_authors && stats.top_authors.length > 0" class="divide-y">
              <div
                v-for="(author, index) in stats.top_authors"
                :key="index"
                class="px-6 py-4 flex items-center hover:bg-gray-50 transition-colors"
              >
                <span class="text-2xl font-bold text-gray-400 mr-4 w-8">{{ index + 1 }}</span>
                <div class="flex-1">
                  <p class="font-bold text-gray-800">{{ author.nickname }}</p>
                  <p class="text-sm text-gray-600">粉丝数: {{ formatNumber(author.followers) }}</p>
                </div>
              </div>
            </div>
            <div v-else class="px-6 py-8 text-center text-gray-500">
              暂无数据
            </div>
          </div>

          <!-- 播放量最高的视频 -->
          <div class="bg-white rounded-lg shadow-md overflow-hidden">
            <div class="bg-gradient-to-r from-green-500 to-green-600 px-6 py-4 text-white">
              <h3 class="text-lg font-bold">🔥 播放量最高的视频</h3>
            </div>
            <div v-if="stats.top_videos && stats.top_videos.length > 0" class="divide-y">
              <div
                v-for="(video, index) in stats.top_videos"
                :key="index"
                class="px-6 py-4 hover:bg-gray-50 transition-colors"
              >
                <div class="flex items-start gap-3">
                  <span class="text-2xl font-bold text-gray-400 flex-shrink-0">{{ index + 1 }}</span>
                  <div class="flex-1 min-w-0">
                    <p class="font-bold text-gray-800 line-clamp-1">{{ video.title }}</p>
                    <p class="text-sm text-gray-600">
                      👤 {{ video.author_name }} | 📺 {{ formatNumber(video.view_count) }} 播放
                    </p>
                  </div>
                </div>
              </div>
            </div>
            <div v-else class="px-6 py-8 text-center text-gray-500">
              暂无数据
            </div>
          </div>
        </div>

        <!-- 刷新按钮 -->
        <div class="mt-8 text-center">
          <button
            @click="loadStatistics"
            class="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-6 rounded-lg transition-colors"
          >
            🔄 刷新数据
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { apiClient } from '../api/client';

interface Statistics {
  total_videos: number;
  total_authors: number;
  total_views: number;
  total_likes: number;
  top_authors: Array<{
    nickname: string;
    followers: number;
    avatar_url?: string;
  }>;
  top_videos: Array<{
    title: string;
    view_count: number;
    author_name: string;
    url: string;
  }>;
}

const stats = ref<Statistics>({
  total_videos: 0,
  total_authors: 0,
  total_views: 0,
  total_likes: 0,
  top_authors: [],
  top_videos: []
});

const loading = ref(false);
const error = ref<string | null>(null);

const formatNumber = (num: number): string => {
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + 'M';
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K';
  }
  return num.toString();
};

const loadStatistics = async () => {
  loading.value = true;
  error.value = null;

  try {
    const response = await apiClient.getStatistics();

    if (response.status === 'success' && response.data) {
      stats.value = response.data;
    } else {
      error.value = response.message || '获取统计信息失败';
    }
  } catch (err: any) {
    error.value = err.message || '网络错误，请检查后端服务是否正常运行';
    console.error('获取统计信息错误:', err);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  loadStatistics();
});
</script>

<style scoped>
.line-clamp-1 {
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
