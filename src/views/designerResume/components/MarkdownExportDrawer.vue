<template>
  <el-drawer
    :model-value="drawer"
    :size="820"
    class="markdown-export-drawer"
    direction="rtl"
    title="Markdown 导出"
    @close="handleClose"
    @open="handleOpen"
  >
    <template #header>
      <div class="markdown-drawer-header">
        <div class="left">
          <el-icon><Document /></el-icon>
          <span class="header-title">Markdown 预览</span>
        </div>
        <el-button
          type="primary"
          size="small"
          :disabled="!markdownContent"
          :loading="downloadLoading"
          @click.stop="downloadMarkdown"
        >
          <el-icon><Download /></el-icon>
          <span v-if="!downloadLoading">下载 Markdown</span>
          <span v-else>生成中...</span>
        </el-button>
      </div>
    </template>

    <div
      v-dompurify-html="renderedContent"
      class="markdown-export-content markdown-body"
    ></div>
  </el-drawer>
</template>

<script lang="ts" setup>
  import { computed, ref } from 'vue';
  import MarkdownIt from 'markdown-it';
  import { Download, Document } from '@element-plus/icons-vue';
  import { ElMessage } from 'element-plus';
  import appStore from '@/store';
  import { resumeJsonToMarkdown } from '@/utils/jsonToMd';

  const emit = defineEmits(['closeMarkdownDrawer']);

  interface MarkdownDrawerProps {
    drawer: boolean;
  }

  defineProps<MarkdownDrawerProps>();

  const md = new MarkdownIt({
    html: true,
    breaks: true,
    linkify: true,
    typographer: true,
    xhtmlOut: true
  });

  const markdownContent = ref('');
  const downloadLoading = ref(false);

  const renderedContent = computed(() => md.render(markdownContent.value || ''));

  const getResumeTitle = () => {
    const { HJNewJsonStore } = appStore.useCreateTemplateStore;
    return HJNewJsonStore.config?.title || HJNewJsonStore.props?.title || 'resume';
  };

  const generateFilename = () => {
    const now = new Date();
    const dateStr = [
      now.getFullYear(),
      String(now.getMonth() + 1).padStart(2, '0'),
      String(now.getDate()).padStart(2, '0')
    ].join('-');
    const timeStr = [
      String(now.getHours()).padStart(2, '0'),
      String(now.getMinutes()).padStart(2, '0')
    ].join('-');
    return `${getResumeTitle()}_${dateStr}_${timeStr}.md`;
  };

  const handleOpen = () => {
    try {
      const { HJNewJsonStore } = appStore.useCreateTemplateStore;
      markdownContent.value = resumeJsonToMarkdown(HJNewJsonStore);
    } catch (error) {
      markdownContent.value = '';
      ElMessage.error('Markdown 转换失败，请检查简历内容');
      console.error('Markdown 转换失败:', error);
    }
  };

  const handleClose = () => {
    emit('closeMarkdownDrawer');
  };

  const downloadMarkdown = async () => {
    if (!markdownContent.value) {
      ElMessage.warning('没有可下载的内容');
      return;
    }

    downloadLoading.value = true;
    try {
      const blob = new Blob([markdownContent.value], { type: 'text/markdown;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = generateFilename();
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
      ElMessage.success('下载开始');
    } catch (error) {
      ElMessage.error('下载失败');
      console.error('Markdown 下载失败:', error);
    } finally {
      downloadLoading.value = false;
    }
  };
</script>

<style src="@/style/markdown.css"></style>
<style lang="scss" scoped>
  .markdown-export-drawer {
    :deep(.el-drawer__body) {
      padding: 0;
      overflow: hidden;
    }

    .markdown-drawer-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      width: 100%;
      padding-right: 20px;

      .left {
        display: flex;
        align-items: center;
        gap: 10px;
      }

      .header-title {
        font-size: 16px;
        font-weight: 500;
      }
    }

    .markdown-export-content {
      overflow-y: auto;
      height: 100%;
      padding: 16px 25px 20px;
      white-space: normal;
    }
  }
</style>
