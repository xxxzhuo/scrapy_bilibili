<template>
  <div class="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow">
    <!-- 缩略图 -->
    <div class="relative bg-gray-200 h-32 flex items-center justify-center overflow-hidden">
      <div class="absolute inset-0 bg-gradient-to-br from-blue-400 to-blue-600 opacity-20"></div>
      <div class="text-6xl">🎬</div>
      <span v-if="video.duration" class="absolute bottom-2 right-2 bg-black bg-opacity-75 text-white px-2 py-1 rounded text-xs">
        {{ formatDuration(video.duration) }}
      </span>
    </div>

    <!-- 内容 -->
    <div class="p-4">
      <!-- 标题 -->
      <h3 class="font-bold text-lg text-gray-800 mb-2 line-clamp-2 hover:text-blue-600 cursor-pointer">
        {{ video.title }}
      </h3>

      <!-- 简介 -->
      <p class="text-sm text-gray-600 mb-3 line-clamp-2">
        {{ video.description || '暂无简介' }}
      </p>

      <!-- 作者信息 -->
      <div class="flex items-center mb-3 pb-3 border-b border-gray-200">
        <div class="w-8 h-8 bg-blue-300 rounded-full flex items-center justify-center text-white text-xs font-bold mr-2">
          {{ video.author_name.substring(0, 1) }}
        </div>
        <span class="text-sm text-gray-700">{{ video.author_name }}</span>
      </div>

      <!-- 统计数据 -->
      <div class="grid grid-cols-3 gap-2 mb-3 text-center text-xs">
        <div class="bg-gray-50 rounded p-2">
          <div class="text-gray-600">播放</div>
          <div class="font-bold text-gray-800">{{ formatNumber(video.view_count) }}</div>
        </div>
        <div class="bg-gray-50 rounded p-2">
          <div class="text-gray-600">点赞</div>
          <div class="font-bold text-gray-800">{{ formatNumber(video.like_count) }}</div>
        </div>
        <div class="bg-gray-50 rounded p-2">
          <div class="text-gray-600">评论</div>
          <div class="font-bold text-gray-800">{{ formatNumber(video.comment_count) }}</div>
        </div>
      </div>

      <!-- BV号和日期 -->
      <div class="text-xs text-gray-500 mb-3">
        <p>BV号: <span class="font-mono text-blue-600">{{ video.bv_id }}</span></p>
        <p>上传: {{ formatDate(video.upload_date) }}</p>
      </div>

      <!-- 操作按钮 -->
      <div class="flex gap-2">
        <button
          @click="openVideo"
          class="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-3 rounded transition-colors text-sm"
        >
          查看详情
        </button>
        <button
          @click="openInBilibili"
          class="flex-1 bg-pink-500 hover:bg-pink-600 text-white font-bold py-2 px-3 rounded transition-colors text-sm"
        >
          B站观看
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { defineProps, defineEmits } from 'vue';
import { Video } from '../api/client';

defineProps<{
  video: Video;
}>();

const emits = defineEmits<{
  'view-detail': [videoId: number];
}>();

const formatNumber = (num: number): string => {
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + 'M';
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K';
  }
  return num.toString();
};

const formatDuration = (seconds: number): string => {
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const secs = seconds % 60;

  if (hours > 0) {
    return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  }
  return `${minutes}:${secs.toString().padStart(2, '0')}`;
};

const formatDate = (dateStr: string | null): string => {
  if (!dateStr) return '未知';
  try {
    const date = new Date(dateStr);
    return date.toLocaleDateString('zh-CN', { year: 'numeric', month: 'short', day: 'numeric' });
  } catch {
    return '未知';
  }
};

const openVideo = () => {
  emits('view-detail', 1);
};

const openInBilibili = () => {
  if (window.location.origin.includes('localhost')) {
    window.open(`https://www.bilibili.com/${1}`, '_blank');
  }
};
</script>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
