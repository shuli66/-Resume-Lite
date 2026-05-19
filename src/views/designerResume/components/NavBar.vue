<template>
  <nav class="nav-box">
    <div class="design-nav-left">
      <div class="return-icon" @click="returnPage">
        <el-icon><ArrowLeftBold /></el-icon>
      </div>

      <div class="resume-title">
        <p v-show="!isShowIpt">
          {{ HJNewJsonStore.config.title }}
          <el-icon :size="20" color="#74a274" @click="changeTitle">
            <Edit />
          </el-icon>
        </p>
        <el-input
          v-show="isShowIpt"
          ref="titleIpf"
          v-model="HJNewJsonStore.config.title"
          autofocus
          placeholder="请输入标题"
          @blur="blurTitle"
        />
      </div>

      <div v-if="draftTips" class="draft-tips-box">
        <span class="draft-tips">{{ draftTips }}</span>
        <svg-icon icon-name="icon-shijian1" color="#999999" size="14px"></svg-icon>
      </div>
    </div>

    <div class="nav-center"></div>

    <div class="nav-right">
      <el-tooltip effect="dark" content="下载到本地" placement="bottom">
        <div class="icon-box icon-download" @click="downloadResume">
          <svg-icon icon-name="icon-xiazai" color="#fff" size="17px"></svg-icon>
          <span class="icon-tips">导出</span>
        </div>
      </el-tooltip>

      <el-tooltip effect="dark" content="保存为草稿" placement="bottom">
        <div class="icon-box" @click="saveDraft">
          <svg-icon icon-name="icon-caogaoxiang1" color="#555" size="17px"></svg-icon>
          <span class="icon-tips">暂存</span>
        </div>
      </el-tooltip>

      <el-tooltip effect="dark" content="预览简历" placement="bottom">
        <div class="icon-box" @click="previewResume">
          <svg-icon icon-name="icon-yulan1" color="#555" size="19px"></svg-icon>
          <span class="icon-tips">预览</span>
        </div>
      </el-tooltip>

      <el-tooltip effect="dark" content="重置所有设置" placement="bottom">
        <div class="icon-box" @click="reset">
          <svg-icon icon-name="icon-zhongzhi" color="#555" size="17px"></svg-icon>
          <span class="icon-tips">重置</span>
        </div>
      </el-tooltip>
    </div>
  </nav>

  <download-dialog
    :dialog-download-visible="dialogDownloadVisible"
    :export-pdf-pay-integral="0"
    :export-img-pay-integral="0"
    :is-downloading="isDownloading"
    @close-download-dialog="closeDownloadDialog"
    @download-file="downloadResumeFile"
    @download-markdown="downloadMDNav"
    @download-json="downloadJSONNav"
  ></download-dialog>
</template>

<script lang="ts" setup>
  import { computed, nextTick, ref, watch } from 'vue';
  import { useRoute, useRouter } from 'vue-router';
  import { storeToRefs } from 'pinia';
  import { debounce } from 'lodash';
  import { ArrowLeftBold, Edit } from '@element-plus/icons-vue';
  import { ElMessage, ElMessageBox, ElNotification } from 'element-plus';
  import 'element-plus/es/components/message-box/style/index';
  import appStore from '@/store';
  import { saveDraftAsync } from '@/http/api/createTemplate';
  import { formatListDate } from '@/utils/common';
  import { isValidTemplateId } from '@/utils/templateId';
  import DownloadDialog from '../../designer/components/DownloadDialog.vue';

  const emit = defineEmits([
    'generateReport',
    'reset',
    'downloadMD',
    'downloadJson',
    'previewResume'
  ]);

  const route = useRoute();
  const router = useRouter();
  const { HJNewJsonStore } = storeToRefs(appStore.useCreateTemplateStore);
  const currentResumeId = computed(() => (route.query.id || route.params.id || '') as string);

  const titleIpf = ref<any>(null);
  const isShowIpt = ref(false);
  const draftTips = ref('');
  const dialogDownloadVisible = ref(false);
  const isDownloading = ref(false);

  const returnPage = () => {
    router.push('/template');
  };

  const changeTitle = () => {
    isShowIpt.value = true;
    nextTick(() => titleIpf.value?.focus());
  };

  const blurTitle = () => {
    isShowIpt.value = false;
  };

  const saveDataToLocal = async (saveType = 'auto') => {
    if (!isValidTemplateId(currentResumeId.value)) {
      ElNotification({
        title: '保存草稿失败',
        message: '模板链接无效，请重新选择模板',
        type: 'error'
      });
      return null;
    }

    if (!HJNewJsonStore.value.componentsTree?.length) {
      ElNotification({
        title: '保存草稿失败',
        message: '简历内容不能为空',
        type: 'error'
      });
      return null;
    }

    try {
      const result = await saveDraftAsync({
        templateId: currentResumeId.value,
        templateJson: HJNewJsonStore.value,
        saveType
      });

      if (result.data.status !== 200) {
        ElNotification({
          title: '保存失败',
          message: result.data.message,
          type: 'error'
        });
        return null;
      }

      draftTips.value = `已保存：${formatListDate(result.data.data.updateDate)}`;
      const savedId = result.data.data.id || result.data.data.templateId;
      if (savedId && savedId !== currentResumeId.value) {
        router.replace({
          path: '/designer',
          query: { id: savedId }
        });
      }
      return '保存草稿成功';
    } catch (error) {
      console.error('保存草稿失败:', error);
      ElNotification({
        title: '保存失败',
        message: '请确认后端服务已启动',
        type: 'error'
      });
      return null;
    }
  };

  const saveDraft = async () => {
    const result = await saveDataToLocal('manual');
    if (result) {
      ElMessage.success('保存草稿成功');
    }
  };

  const debouncedSave = debounce(() => {
    saveDataToLocal();
  }, 5000);

  watch(
    () => HJNewJsonStore.value,
    (newVal, oldVal) => {
      if (newVal && oldVal?.id) {
        debouncedSave();
      }
    },
    { deep: true }
  );

  const previewResume = () => {
    emit('previewResume');
  };

  const downloadResume = () => {
    dialogDownloadVisible.value = true;
  };

  const closeDownloadDialog = () => {
    dialogDownloadVisible.value = false;
  };

  const downloadResumeFile = async (type: string) => {
    if (isDownloading.value) {
      ElNotification({
        title: '提示',
        message: '正在处理下载请求，请稍候...',
        type: 'warning',
        duration: 2000
      });
      return;
    }

    if (!isValidTemplateId(currentResumeId.value)) {
      ElNotification({
        title: '下载失败',
        message: '模板链接无效，请重新选择模板',
        type: 'error'
      });
      return;
    }

    isDownloading.value = true;
    try {
      const data = await saveDataToLocal();
      if (data) {
        emit('generateReport', type);
        closeDownloadDialog();
      }
    } catch (error) {
      console.error('下载失败:', error);
      ElNotification({
        title: '下载失败',
        message: '下载过程中发生错误',
        type: 'error'
      });
    } finally {
      isDownloading.value = false;
    }
  };

  const downloadMDNav = async () => {
    const loadingMessage = ElMessage({
      message: '正在保存草稿...',
      type: 'info',
      duration: 0,
      showClose: false
    });

    try {
      const data = await saveDataToLocal();
      if (data) {
        closeDownloadDialog();
        emit('downloadMD');
      }
    } finally {
      loadingMessage.close();
    }
  };

  const downloadJSONNav = async () => {
    const loadingMessage = ElMessage({
      message: '正在准备下载...',
      type: 'info',
      duration: 0,
      showClose: false
    });

    try {
      await saveDataToLocal();
      closeDownloadDialog();
      emit('downloadJson');
    } finally {
      loadingMessage.close();
    }
  };

  const reset = () => {
    ElMessageBox.confirm('此操作会重置简历至初始状态，是否继续?', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
      .then(() => {
        emit('reset');
        draftTips.value = '';
      })
      .catch(() => {});
  };

  defineExpose({
    saveDataToLocal
  });
</script>

<style lang="scss" scoped>
  .nav-box {
    height: 50px;
    width: 100%;
    background-color: #fff;
    position: sticky;
    top: 0;
    display: flex;
    box-shadow: 0 5px 21px 0 rgb(78 78 78 / 5%);
    z-index: 20;
  }

  .design-nav-left {
    display: flex;
    align-items: center;
    user-select: none;
    padding-left: 20px;
  }

  .return-icon {
    width: 30px;
    height: 30px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-right: 10px;
    transition: opacity 0.3s;

    &:hover {
      opacity: 0.8;
    }
  }

  .resume-title {
    flex-shrink: 0;

    p {
      display: flex;
      align-items: center;
      font-size: 16px;
    }

    .el-icon {
      margin-left: 5px;
      cursor: pointer;
      margin-top: 1px;
    }

    .el-input {
      width: 200px;
    }
  }

  .draft-tips-box {
    height: 100%;
    display: flex;
    align-items: center;
    margin-left: 15px;
    flex-shrink: 0;

    .draft-tips {
      margin-right: 7px;
      font-size: 12px;
      color: #999;
    }
  }

  .nav-center {
    flex: 1;
  }

  .nav-right {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding-right: 50px;
  }

  .icon-box {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #555;
    cursor: pointer;
    padding: 0 15px;
    height: 100%;
    transition: all 0.3s;

    &:hover {
      background-color: rgba($color: #74a274, $alpha: 0.1);
      color: #74a274;
    }

    .icon-tips {
      font-size: 12px;
      margin-top: 8px;
    }
  }

  .icon-download {
    background-color: rgba($color: #74a274, $alpha: 1);
    color: #fff;

    &:hover {
      background-color: rgba($color: #74a274, $alpha: 0.9);
      color: #fff;
    }
  }
</style>
