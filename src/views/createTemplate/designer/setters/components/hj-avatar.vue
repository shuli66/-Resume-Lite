<template>
  <div class="avatar-editor">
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
    <div class="tips-box">
      <slot name="label-right"></slot>
      <span>{{ moduleItem.dataSource[keyValue].label || '上传照片' }}</span>
      <p class="tips">点击左侧方框上传头像，支持 jpg、jpeg、png、gif、webp，大小不超过 5M。</p>
    </div>
  </div>
</template>
<script lang="ts" setup>
  import CONFIG from '@/config';
  import appStore from '@/store';
  import { UploadProps } from 'element-plus';
  import { useGetSelectedModule } from '../../hooks/useGetSelectedModule';
  import { IModule } from '@/views/createTemplate/types/IHJNewSchema';
  import { resolveFileUrl } from '@/utils/resolveFileUrl';

  const props = defineProps<{
    modelValue: string;
    label: string;
    keyValue: string;
    module: IModule;
  }>();

  // 选中的module
  const moduleItem = useGetSelectedModule(props.module.id);

  const previewUrl = computed(() => resolveFileUrl(moduleItem.dataSource[props.keyValue]?.value));

  // 上传文件地址
  const uploadAddress = () => {
    return CONFIG.serverAddress + '/huajian/upload/file/avatar';
  };

  const handleAvatarSuccess: UploadProps['onSuccess'] = (response) => {
    const fileUrl = response?.data?.fileUrl || response?.data?.data?.fileUrl;
    if (response?.status !== 200 || !fileUrl) {
      ElMessage.error(response?.message || '头像上传失败');
      return;
    }
    moduleItem.dataSource[props.keyValue].value = fileUrl;
  };

  const beforeAvatarUpload: UploadProps['beforeUpload'] = (rawFile) => {
    if (!rawFile.type?.startsWith('image/')) {
      ElMessage.error('头像仅支持图片文件');
      return false;
    }
    if (rawFile.size / 1024 / 1024 > 5) {
      ElMessage.error('头像不能大于 5M');
      return false;
    }
    return true;
  };
</script>
<style lang="scss" scoped>
  .avatar-editor {
    display: flex;
    height: 80px;
    .hj-avatar-uploader {
      height: 100%;
      :deep(.el-upload) {
        border: 1px dashed var(--el-border-color);
        border-radius: 6px;
        cursor: pointer;
        position: relative;
        overflow: hidden;
        transition: var(--el-transition-duration-fast);
        height: 100% !important;
        width: 80px !important;
        img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
      }
    }
  }

  .hj-avatar-uploader .el-upload:hover {
    border-color: var(--el-color-primary);
  }

  .el-icon.avatar-uploader-icon {
    font-size: 28px;
    color: #8c939d;
    width: 100%;
    height: 100%;
    text-align: center;
  }

  .tips-box {
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding-left: 20px;
    flex: 1;
    height: 100%;
    position: relative;
    span {
      font-size: 16px;
      line-height: 20px;
      color: rgb(130, 139, 162);
      margin-bottom: 2px;
    }
    .tips {
      margin-top: 2px;
      color: #8c939d;
      font-size: 12px;
      margin-top: 5px;
      text-align: justify;
    }
    :deep(.field-label-right-box) {
      position: absolute;
      right: 0;
      top: 0;
    }
  }
</style>
