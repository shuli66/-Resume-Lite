import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router';
import { closeGlobalLoading } from '@/utils/common';
import { title } from '@/config/seo';

const Designer = () => import('@/views/designerResume/index.vue');
const Index = () => import('@/views/index/index.vue');
const PdfPreview = () => import('@/views/PdfPreview/index.vue');
const ResumePreview = () => import('@/views/createTemplate/previewer/index.vue');
const ResumeList = () => import('@/views/resume/index.vue');
const Template = () => import('@/views/template/index.vue');
const NotFoundPage = () => import('@/views/404/index.vue');

const routes: Array<RouteRecordRaw> = [
  {
    path: '/',
    name: 'Index',
    meta: {
      title: title,
      keepAlive: true,
      isShowComNav: false,
    },
    component: Index
  },
  {
    path: '/designer',
    name: 'Designer',
    meta: {
      title: '设计',
      keepAlive: true,
      isShowComNav: false,
    },
    component: Designer
  },
  {
    path: '/pdfPreview',
    name: 'PdfPreview',
    meta: {
      title: '简历预览',
      keepAlive: false,
      isShowComNav: false,
    },
    component: PdfPreview
  },
  {
    path: '/resumePreview',
    name: 'ResumePreview',
    meta: {
      title: '简历预览',
      keepAlive: false,
      isShowComNav: false,
    },
    component: ResumePreview
  },
  {
    path: '/template',
    name: 'Template',
    meta: {
      title: '模板',
      keepAlive: true,
      isShowComNav: true,
    },
    component: Template
  },
  {
    path: '/resume',
    name: 'Resume',
    meta: {
      title: '我的简历',
      keepAlive: true,
      isShowComNav: true,
    },
    component: ResumeList
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    meta: {
      title: '404',
      keepAlive: false,
      isShowComNav: false,
    },
    component: NotFoundPage
  }
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
});

router.beforeEach((to, from, next) => {
  if (to.meta.title) {
    document.title = to.meta.title as string;
  }
  next();
});

router.afterEach(() => {
  closeGlobalLoading();
});

export default router;
