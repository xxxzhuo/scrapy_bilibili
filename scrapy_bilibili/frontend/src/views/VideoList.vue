<template>
  <div class="min-h-screen bg-gray-50">
    <!-- 顶部搜索栏 -->
    <div class="bg-white border-b border-gray-200 sticky top-0 z-10">
      <div class="max-w-6xl mx-auto px-4 py-4">
        <div class="flex gap-4 items-center">
          <input
            v-model="searchQuery"
            @keyup.enter="handleSearch"
            type="text"
            placeholder="搜索视频标题或简介..."
            class="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button
            @click="handleSearch"
            class="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-6 rounded-lg transition-colors"
          >
            🔍 搜索
          </button>
          <button
            @click="resetSearch"
            class="bg-gray-300 hover:bg-gray-400 text-gray-800 font-bold py-2 px-6 rounded-lg transition-colors"
          >
            重置
          </button>
        </div>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="max-w-6xl mx-auto px-4 py-8">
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
          @click="loadVideos"
          class="mt-2 bg-red-600 hover:bg-red-700 text-white font-bold py-2 px-4 rounded transition-colors"
        >
          重试
        </button>
      </div>

      <!-- 视频网格 -->
      <div v-else>
        <!-- 结果统计 -->
        <div class="mb-6">
          <h2 class="text-2xl font-bold text-gray-800">
            🎬 视频列表
            <span class="text-gray-500 text-lg ml-2">共 {{ totalVideos }} 个视频</span>
          </h2>
        </div>

        <!-- 视频卡片网格 -->
        <div v-if="videos.length > 0" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          <VideoCard
            v-for="video in videos"
            :key="video.id"
            :video="video"
            @view-detail="showVideoDetail"
          />
        </div>

        <!-- 空状态 -->
        <div v-else class="text-center py-12">
          <div class="text-6xl mb-4">📭</div>
          <p class="text-gray-600 text-lg">未找到视频</p>
        </div>

        <!-- 分页 -->
        <div v-if="videos.length > 0" class="flex justify-center items-center gap-2">
          <button
            @click="previousPage"
            :disabled="currentPage === 1"
            class="px-4 py-2 rounded border border-gray-300 hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            ⬅️ 上一页
          </button>

          <div class="flex gap-2 items-center">
            <span v-for="page in visiblePages" :key="page">
              <button
                v-if="page === '...'"
                disabled
                class="px-2 py-2 text-gray-600"
              >
                ...
              </button>
              <button
                v-else
                @click="goToPage(page as number)"
                :class="[
                  'px-3 py-2 rounded border',
                  currentPage === page
                    ? 'bg-blue-600 text-white border-blue-600'
                    : 'border-gray-300 hover:bg-gray-100'
                ]"
              >
                {{ page }}
              </button>
            </span>
          </div>

          <button
            @click="nextPage"
            :disabled="currentPage === totalPages"
            class="px-4 py-2 rounded border border-gray-300 hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            下一页 ➡️
          </button>
        </div>

        <!-- 页码信息 -->
        <div v-if="videos.length > 0" class="text-center mt-4 text-gray-600 text-sm">
          第 {{ currentPage }} / {{ totalPages }} 页 | 每页 {{ perPage }} 个
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { apiClient, type Video } from '../api/client';
import VideoCard from '../components/VideoCard.vue';

const videos = ref<Video[]>([]);
const loading = ref(false);
const error = ref<string | null>(null);
const currentPage = ref(1);
const perPage = ref(9);
const totalVideos = ref(0);
const searchQuery = ref('');
const currentSearch = ref('');

const totalPages = computed(() => Math.ceil(totalVideos.value / perPage.value));

const visiblePages = computed(() => {
  const pages: (number | string)[] = [];
  const maxVisible = 5;

  if (totalPages.value <= maxVisible) {
    for (let i = 1; i <= totalPages.value; i++) {
      pages.push(i);
    }
  } else {
    let start = Math.max(1, currentPage.value - 2);
    let end = Math.min(totalPages.value, currentPage.value + 2);

    if (start > 1) {
      pages.push(1);
      if (start > 2) pages.push('...');
    }

    for (let i = start; i <= end; i++) {
      pages.push(i);
    }

    if (end < totalPages.value) {
      if (end < totalPages.value - 1) pages.push('...');
      pages.push(totalPages.value);
    }
  }

  return pages;
});

const loadVideos = async () => {
  loading.value = true;
  error.value = null;

  try {
    const response = await apiClient.getVideos(currentPage.value, perPage.value, currentSearch.value);

    if (response.status === 'success' && response.data) {
      videos.value = response.data;
      totalVideos.value = response.total || 0;
    } else {
      error.value = response.message || '获取视频列表失败';
    }
  } catch (err: any) {
    error.value = err.message || '网络错误，请检查后端服务是否正常运行';
    console.error('获取视频列表错误:', err);
  } finally {
    loading.value = false;
  }
};

const handleSearch = () => {
  currentSearch.value = searchQuery.value;
  currentPage.value = 1;
  loadVideos();
};

const resetSearch = () => {
  searchQuery.value = '';
  currentSearch.value = '';
  currentPage.value = 1;
  loadVideos();
};

const previousPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--;
    loadVideos();
  }
};

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++;
    loadVideos();
  }
};

const goToPage = (page: number) => {
  currentPage.value = page;
  loadVideos();
};

const showVideoDetail = (videoId: number) => {
  console.log('查看视频详情:', videoId);
};

onMounted(() => {
  loadVideos();
});
</script>
