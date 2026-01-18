<template>
  <div class="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow">
    <!-- 背景 -->
    <div class="h-24 bg-gradient-to-r from-blue-400 to-blue-600"></div>

    <!-- 头像和信息 -->
    <div class="px-4 pb-4">
      <!-- 头像 -->
      <div class="flex justify-center -mt-12 mb-3">
        <div class="w-24 h-24 bg-gradient-to-br from-pink-300 to-pink-500 rounded-full flex items-center justify-center text-white text-4xl border-4 border-white shadow-lg">
          {{ author.nickname.substring(0, 1) }}
        </div>
      </div>

      <!-- 昵称和认证 -->
      <h3 class="text-center font-bold text-lg text-gray-800 mb-1">{{ author.nickname }}</h3>
      <div class="text-center">
        <span v-if="author.verified" class="inline-block bg-blue-100 text-blue-700 text-xs font-bold px-2 py-1 rounded-full">
          ✓ 已认证
        </span>
        <span v-if="author.verification_type" class="text-xs text-gray-500 ml-1">{{ author.verification_type }}</span>
      </div>

      <!-- 简介 -->
      <p class="text-sm text-gray-600 text-center my-3 line-clamp-2">
        {{ author.description || '暂无简介' }}
      </p>

      <!-- 统计数据 -->
      <div class="grid grid-cols-3 gap-2 mb-4 text-center text-xs">
        <div class="bg-blue-50 rounded p-2">
          <div class="text-gray-600">粉丝</div>
          <div class="font-bold text-blue-600">{{ formatNumber(author.followers) }}</div>
        </div>
        <div class="bg-green-50 rounded p-2">
          <div class="text-gray-600">视频</div>
          <div class="font-bold text-green-600">{{ author.video_count }}</div>
        </div>
        <div class="bg-purple-50 rounded p-2">
          <div class="text-gray-600">关注</div>
          <div class="font-bold text-purple-600">{{ formatNumber(author.following) }}</div>
        </div>
      </div>

      <!-- 地区和性别 -->
      <div class="text-xs text-gray-500 text-center mb-3">
        <p v-if="author.region">📍 {{ author.region }}</p>
        <p v-if="author.gender">性别: {{ author.gender }}</p>
      </div>

      <!-- 操作按钮 -->
      <div class="flex gap-2">
        <button
          @click="viewAuthor"
          class="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-3 rounded transition-colors text-sm"
        >
          查看作者
        </button>
        <button
          @click="visitBilibili"
          class="flex-1 bg-pink-500 hover:bg-pink-600 text-white font-bold py-2 px-3 rounded transition-colors text-sm"
        >
          访问主页
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { defineProps, defineEmits } from 'vue';
import { Author } from '../api/client';

defineProps<{
  author: Author;
}>();

const emits = defineEmits<{
  'view-author': [authorId: number];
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

const viewAuthor = () => {
  emits('view-author', 1);
};

const visitBilibili = () => {
  window.open('https://www.bilibili.com', '_blank');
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
