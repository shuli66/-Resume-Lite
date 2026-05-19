<template>
  <el-dialog
    :model-value="dialogVisible"
    width="520px"
    :close-on-click-modal="false"
    class="export-process-dialog"
    append-to-body
    destroy-on-close
    @close="cancle"
  >
    <template #header>
      <div class="export-header">
        <h1 class="export-title">{{ statusText }}</h1>
      </div>
    </template>

    <div class="export-content">
      <template v-if="dialogVisible">
        <div v-if="percentageNum < 100" class="loading-state">
          <el-progress
            type="circle"
            :percentage="percentageNum"
            :width="150"
            color="#64748b"
          />
          <p class="loading-text">正在生成文件，请稍候...</p>
        </div>

        <div v-else class="completion-state">
          <div class="success-circle">
            <el-icon><Check /></el-icon>
          </div>
          <h2 class="completion-title">导出完成</h2>
          <p class="completion-subtitle">
            浏览器已经开始下载文件，弹窗稍后会自动关闭。
          </p>
        </div>
      </template>
    </div>

    <template #footer>
      <span class="export-footer">
        <el-button @click="cancle">
          {{ percentageNum === 100 ? '关闭' : '取消' }}
        </el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script lang="ts" setup>
  import { Check } from '@element-plus/icons-vue';
  import { ref, watch } from 'vue';

  const emit = defineEmits(['cancle']);

  interface TDialog {
    dialogVisible: boolean;
    percentageNum: number;
  }

  const props = withDefaults(defineProps<TDialog>(), {
    dialogVisible: false,
    percentageNum: 1
  });

  const statusText = ref('导出中');

  watch(
    () => props.percentageNum,
    (newVal) => {
      if (props.dialogVisible) {
        statusText.value = newVal === 100 ? '导出完成' : '导出中';
      }
    },
    { immediate: true }
  );

  const cancle = () => {
    emit('cancle');
  };
</script>

<style lang="scss" scoped>
  .export-process-dialog {
    border-radius: 16px;
    overflow: hidden;
  }

  .export-header {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 18px 0;
    background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
    color: #334155;
  }

  .export-title {
    font-size: 18px;
    font-weight: 600;
    margin: 0;
  }

  .export-content {
    min-height: 260px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }

  .loading-state,
  .completion-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 18px;
  }

  .loading-text,
  .completion-subtitle {
    color: #64748b;
    font-size: 14px;
    line-height: 1.7;
    margin: 0;
  }

  .success-circle {
    width: 76px;
    height: 76px;
    border-radius: 50%;
    background: linear-gradient(135deg, #10b981, #34d399);
    color: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 36px;
    box-shadow: 0 0 16px rgba(16, 185, 129, 0.35);
  }

  .completion-title {
    font-size: 20px;
    font-weight: 600;
    color: #1e293b;
    margin: 0;
  }

  .export-footer {
    display: flex;
    justify-content: center;
  }
</style>
