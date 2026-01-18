<template>
  <div id="app" class="flex flex-col min-h-screen">
    <!-- 导航栏 -->
    <nav class="bg-white border-b border-gray-200 sticky top-0 z-50 shadow-sm">
      <div class="max-w-6xl mx-auto px-4 py-4">
        <div class="flex items-center justify-between">
          <!-- Logo和标题 -->
          <router-link to="/" class="flex items-center gap-3 text-xl font-bold text-blue-600 hover:text-blue-700">
            <span class="text-3xl">🎥</span>
            <span>Bilibili数据展示</span>
          </router-link>

          <!-- 导航菜单 -->
          <div class="flex gap-6 items-center">
            <router-link
              to="/"
              :class="[
                'font-bold transition-colors',
                $route.path === '/'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-700 hover:text-blue-600'
              ]"
            >
              📊 仪表板
            </router-link>

            <router-link
              to="/videos"
              :class="[
                'font-bold transition-colors',
                $route.path === '/videos'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-700 hover:text-blue-600'
              ]"
            >
              🎬 视频
            </router-link>

            <router-link
              to="/authors"
              :class="[
                'font-bold transition-colors',
                $route.path === '/authors'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-700 hover:text-blue-600'
              ]"
            >
              👥 作者
            </router-link>

            <!-- API状态指示 -->
            <div class="flex items-center gap-2 ml-4 pl-4 border-l border-gray-200">
              <div
                :class="[
                  'w-3 h-3 rounded-full',
                  apiStatus === 'online' ? 'bg-green-500 animate-pulse' : 'bg-red-500'
                ]"
              ></div>
              <span class="text-xs font-bold" :class="apiStatus === 'online' ? 'text-green-600' : 'text-red-600'">
                {{ apiStatus === 'online' ? '在线' : '离线' }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </nav>

    <!-- 主内容区 -->
    <main class="flex-1">
      <router-view />
    </main>

    <!-- 页脚 -->
    <footer class="bg-gray-800 text-gray-400 py-8 mt-12 border-t border-gray-700">
      <div class="max-w-6xl mx-auto px-4">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-8 mb-8">
          <!-- 项目信息 -->
          <div>
            <h3 class="font-bold text-white mb-3">📺 Bilibili数据展示</h3>
            <p class="text-sm">
              一个基于Vue3 + Flask的Bilibili视频爬虫展示系统，用于展示爬取的视频和作者数据。
            </p>
          </div>

          <!-- 快速链接 -->
          <div>
            <h3 class="font-bold text-white mb-3">🔗 快速链接</h3>
            <ul class="text-sm space-y-2">
              <li><router-link to="/" class="hover:text-white transition-colors">数据仪表板</router-link></li>
              <li><router-link to="/videos" class="hover:text-white transition-colors">视频列表</router-link></li>
              <li><router-link to="/authors" class="hover:text-white transition-colors">作者列表</router-link></li>
            </ul>
          </div>

          <!-- 技术栈 -->
          <div>
            <h3 class="font-bold text-white mb-3">🛠️ 技术栈</h3>
            <ul class="text-sm space-y-2">
              <li>Frontend: Vue3 + TypeScript + Tailwind CSS</li>
              <li>Backend: Flask + SQLAlchemy</li>
              <li>Database: SQLite / MySQL</li>
              <li>Scraper: Scrapy</li>
            </ul>
          </div>
        </div>

        <!-- 分隔线 -->
        <div class="border-t border-gray-700 pt-8">
          <div class="flex items-center justify-between">
            <p class="text-sm">
              © 2024 Bilibili数据展示项目. 所有权利保留。
            </p>
            <div class="text-sm space-x-4">
              <a href="#" class="hover:text-white transition-colors">隐私政策</a>
              <a href="#" class="hover:text-white transition-colors">服务条款</a>
              <a href="#" class="hover:text-white transition-colors">联系我们</a>
            </div>
          </div>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { apiClient } from './api/client';

const apiStatus = ref<'online' | 'offline'>('offline');

// 检查API状态
const checkApiStatus = async () => {
  try {
    const response = await apiClient.healthCheck();
    if (response.status === 'ok') {
      apiStatus.value = 'online';
    }
  } catch {
    apiStatus.value = 'offline';
  }
};

onMounted(() => {
  checkApiStatus();
  // 每30秒检查一次API状态
  setInterval(checkApiStatus, 30000);
});
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  width: 100%;
  height: 100%;
}

#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* 全局动画 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

main > * {
  animation: fadeIn 0.3s ease-out;
}
</style>
