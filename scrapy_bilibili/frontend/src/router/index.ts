import { createRouter, createWebHistory } from 'vue-router';
import Dashboard from '../views/Dashboard.vue';
import VideoList from '../views/VideoList.vue';
import AuthorList from '../views/AuthorList.vue';

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard,
    meta: { title: '数据仪表板' }
  },
  {
    path: '/videos',
    name: 'Videos',
    component: VideoList,
    meta: { title: '视频列表' }
  },
  {
    path: '/authors',
    name: 'Authors',
    component: AuthorList,
    meta: { title: '作者列表' }
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title} - Bilibili数据展示`;
  next();
});

export default router;
