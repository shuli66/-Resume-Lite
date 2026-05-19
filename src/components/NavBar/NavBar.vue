<template>
  <div class="nav-bar-box">
    <logo-com></logo-com>
    <div class="center">
      <el-menu
        :default-active="route.path"
        class="el-menu-demo"
        mode="horizontal"
        :ellipsis="false"
        router
      >
        <el-menu-item index="/">首页</el-menu-item>
        <el-menu-item index="/template">模板</el-menu-item>
        <el-menu-item index="/resume">我的简历</el-menu-item>
      </el-menu>
    </div>
    <div class="right">
      <el-button type="primary" @click="toDesigner">创建简历</el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router';
import LogoCom from '@/components/LogoCom/LogoCom.vue';

const route = useRoute();
const router = useRouter();

const toDesigner = () => {
  router.push('/template');
};
</script>

<style lang="scss" scoped>
.nav-bar-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 20px;
  background-color: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

  .center {
    flex: 1;
    display: flex;
    justify-content: center;

    .el-menu-demo {
      border-bottom: none;
    }
  }

  .right {
    display: flex;
    align-items: center;
    gap: 15px;
  }
}
</style>
