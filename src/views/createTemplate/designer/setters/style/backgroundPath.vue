<template>
  <div class="avatar-editor">
    <el-form-item label="背景图片">
      <el-upload
        class="hj-avatar-uploader"
        :action="uploadAddress()"
        :headers="{ Authorization: appStore.useTokenStore.token }"
        :show-file-list="false"
        :on-success="handleAvatarSuccess"
        :before-upload="beforeAvatarUpload"
        accept=".jpg,.jpeg,.png,.gif,.webp,.JPG,.JPEG,.PNG,.GIF,.WEBP"
      >
        <img
          v-if="previewUrl"
          :src="previewUrl"
          class="avatar"
        />
        <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
      </el-upload>
      <p class="tips">背景图片大小不能超过 5M，仅支持 jpg、jpeg、png、gif、webp 格式</p>
    </el-form-item>
  </div>
</template>
<script lang="ts" setup>
  import CONFIG from '@/config';
  import appStore from '@/store';
  import { UploadProps } from 'element-plus';
  import { resolveFileUrl } from '@/utils/resolveFileUrl';
  import { useModuleWithStyle } from './useModuleWithStyle';

  const props = defineProps<{
    id?: string;
    customCssProp?: string;
  }>();

  // 选中的module
  const { module } = useModuleWithStyle(props.id, props.customCssProp);

  const previewUrl = computed(() => resolveFileUrl(module.value?.css?.backgroundPath));

  // 上传文件地址
  const uploadAddress = () => {
    return CONFIG.serverAddress + '/huajian/upload/file/templateBackgroundImg';
  };

  const handleAvatarSuccess: UploadProps['onSuccess'] = (response) => {
    const fileUrl = response?.data?.fileUrl || response?.data?.data?.fileUrl;
    if (!fileUrl) {
      ElMessage.error('背景图上传失败');
      return;
    }
    module.value.css.backgroundPath = fileUrl;
  };

  const beforeAvatarUpload: UploadProps['beforeUpload'] = (rawFile) => {
    if (!rawFile.type?.startsWith('image/')) {
      ElMessage.error('背景图片仅支持图片文件');
      return false;
    }
    if (rawFile.size / 1024 / 1024 > 5) {
      ElMessage.error('背景图片不能大于 5M');
      return false;
    }
    return true;
  };
</script>
<style lang="scss">
  .hj-avatar-uploader .el-upload {
    border: 1px dashed var(--el-border-color);
    border-radius: 6px;
    cursor: pointer;
    position: relative;
    overflow: hidden;
    transition: var(--el-transition-duration-fast);
    height: 150px;
    width: 300px !important;
    img {
      width: 100%;
      height: 100%;
    }
  }

  .hj-avatar-uploader .el-upload:hover {
    border-color: var(--el-color-primary);
  }

  .el-icon.avatar-uploader-icon {
    font-size: 28px;
    color: #8c939d;
    width: 300px;
    height: 178px;
    text-align: center;
  }

  .avatar-editor {
    .tips {
      color: #8c939d;
      font-size: 12px;
      margin-top: 5px;
    }
    .el-form-item__content {
      display: flex;
      flex-direction: column;
      align-items: flex-start;
    }
  }
</style>
