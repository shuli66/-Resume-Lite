<template>
  <el-config-provider size="default" :locale="zhCn">
    <!-- 导航栏 -->
    <nav-bar
      v-if="route.meta.isShowComNav"
      :key="refreshUuid"
      bg-color="#fff"
      font-color="green"
      position="sticky"
      icon-color="green"
    ></nav-bar>
    <router-view v-slot="{ Component }">
      <component :is="Component" v-show="!isLoading" :key="refreshUuid" />
    </router-view>
    <loading-com-vue v-show="isLoading"></loading-com-vue>
  </el-config-provider>
</template>
<script lang="ts" setup>
  import LoadingComVue from '@/components/Loading/LoadingCom.vue'; // 全局等待层

  import appStore from './store';
  import { storeToRefs } from 'pinia';
  import zhCn from 'element-plus/es/locale/lang/zh-cn';

  const { isLoading } = storeToRefs(appStore.useLoadingStore);
  const { refreshUuid } = appStore.useRefreshStore;
  const route = useRoute();

  watchEffect(() => {
    const canonical: HTMLLinkElement | null = document.querySelector('link[rel="canonical"]');
    const url = `${window.location.origin}${route.fullPath}`;

    if (canonical) {
      canonical.href = url;
    } else {
      const link = document.createElement('link');
      link.rel = 'canonical';
      link.href = url;
      document.head.appendChild(link);
    }
  });
</script>
<style>
  /* 设置了打印会出现问题 */
  #app {
    /* min-width: 1300px; */
  }
</style>
