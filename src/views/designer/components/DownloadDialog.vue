<template>
  <el-dialog
    class="download-resume-dialog"
    :model-value="dialogDownloadVisible"
    title="下载简历"
    width="680px"
    append-to-body
    :close-on-click-modal="false"
    @close="handleClose"
  >
    <div class="download-content">
      <div class="download-options">
        <button
          v-for="item in downloadOptions"
          :key="item.type"
          class="download-card"
          :class="`gradient-${item.gradient}`"
          type="button"
          :disabled="isDownloading"
          @click="handleDownload(item.type)"
        >
          <span v-if="item.recommended" class="recommend-badge">推荐</span>
          <span class="card-icon">
            <svg-icon :icon-name="item.icon" color="#fff" size="32px" />
          </span>
          <span class="card-title">{{ item.title }}</span>
          <span class="card-description">{{ item.description }}</span>
        </button>
      </div>
      <p class="download-tip">所有导出均为本地免费下载，文件会直接保存到浏览器下载目录。</p>
    </div>
  </el-dialog>
</template>

<script lang="ts" setup>
  import { ElMessage } from 'element-plus';

  const emit = defineEmits([
    'closeDownloadDialog',
    'downloadFile',
    'downloadMarkdown',
    'download-json'
  ]);

  interface TDialog {
    dialogDownloadVisible: boolean;
    exportPdfPayIntegral?: number;
    exportImgPayIntegral?: number;
    isDownloading?: boolean;
  }

  const props = withDefaults(defineProps<TDialog>(), {
    dialogDownloadVisible: false,
    exportPdfPayIntegral: 0,
    exportImgPayIntegral: 0,
    isDownloading: false
  });

  const downloadOptions = [
    {
      type: 'pdf',
      icon: 'icon-pdf',
      title: '下载 PDF',
      description: '适合打印、在线投递',
      gradient: 'orange',
      recommended: true
    },
    {
      type: 'img',
      icon: 'icon-tupian',
      title: '下载图片',
      description: '适合微信、QQ 发送',
      gradient: 'purple'
    },
    {
      type: 'md',
      icon: 'icon-markdown-line',
      title: '下载 Markdown',
      description: '适合提取简历内容',
      gradient: 'blue'
    },
    {
      type: 'json',
      icon: 'icon-json',
      title: '下载 JSON',
      description: '适合备份和二次编辑',
      gradient: 'teal'
    }
  ] as const;

  const handleDownload = (type: string) => {
    if (props.isDownloading) {
      ElMessage.warning('正在下载中，请稍候...');
      return;
    }

    if (type === 'md') {
      emit('downloadMarkdown');
      return;
    }

    if (type === 'json') {
      emit('download-json');
      return;
    }

    emit('downloadFile', type);
  };

  const handleClose = () => {
    emit('closeDownloadDialog');
  };
</script>

<style lang="scss" scoped>
  .download-resume-dialog {
    :deep(.el-dialog__body) {
      padding: 0;
    }
  }

  .download-content {
    padding: 4px 24px 24px;
  }

  .download-options {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 18px;
  }

  .download-card {
    position: relative;
    min-height: 150px;
    border: 0;
    border-radius: 18px;
    padding: 22px 18px;
    cursor: pointer;
    color: #fff;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    box-shadow: 0 10px 24px rgba(15, 23, 42, 0.12);
    transition:
      transform 0.2s ease,
      box-shadow 0.2s ease,
      opacity 0.2s ease;

    &:hover:not(:disabled) {
      transform: translateY(-3px);
      box-shadow: 0 16px 32px rgba(15, 23, 42, 0.18);
    }

    &:disabled {
      cursor: wait;
      opacity: 0.72;
    }
  }

  .gradient-purple {
    background: linear-gradient(135deg, #8b5cf6 0%, #4f46e5 100%);
  }

  .gradient-orange {
    background: linear-gradient(135deg, #fb923c 0%, #ea580c 100%);
  }

  .gradient-blue {
    background: linear-gradient(135deg, #38bdf8 0%, #2563eb 100%);
  }

  .gradient-teal {
    background: linear-gradient(135deg, #2dd4bf 0%, #0f766e 100%);
  }

  .recommend-badge {
    position: absolute;
    top: 10px;
    left: 12px;
    padding: 3px 9px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.22);
    font-size: 12px;
    font-weight: 600;
  }

  .card-icon {
    width: 54px;
    height: 54px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.2);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .card-title {
    font-size: 17px;
    font-weight: 700;
  }

  .card-description {
    font-size: 13px;
    opacity: 0.92;
  }

  .download-tip {
    margin: 18px 0 0;
    text-align: center;
    color: #64748b;
    font-size: 13px;
  }
</style>
