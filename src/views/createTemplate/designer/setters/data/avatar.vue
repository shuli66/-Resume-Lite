<template>
  <div class="avatar-editor">
    <el-form-item label="头像上传:">
      <el-upload
        class="hj-avatar-uploader"
        :action="uploadAddress()"
        :headers="{ Authorization: appStore.useTokenStore.token }"
        :show-file-list="false"
        :on-success="handleAvatarSuccess"
        :before-upload="beforeAvatarUpload"
        accept=".jpg,.jpeg,.png,.gif,.webp,.JPG,.JPEG,.PNG,.GIF,.WEBP"
      >
        <img v-if="previewUrl" :src="previewUrl" class="avatar" />
        <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
      </el-upload>
      <p class="tips">点击上方方框上传头像，支持 jpg、jpeg、png、gif、webp，大小不超过 5M。</p>
    </el-form-item>
  </div>
</template>
<script lang="ts" setup>
  import CONFIG from '@/config';
  import appStore from '@/store';
  import { UploadProps } from 'element-plus';
  import { resolveFileUrl } from '@/utils/resolveFileUrl';
  import { useGetSelectedModule } from '../../hooks/useGetSelectedModule';

  const props = defineProps<{
    id: string;
  }>();

  // 选中的module
  const module = useGetSelectedModule(props.id);

  const previewUrl = computed(() => resolveFileUrl(module.dataSource.avatar));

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
    module.dataSource.avatar = fileUrl;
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
<style lang="scss">
  .hj-avatar-uploader .el-upload {
    border: 1px dashed var(--el-border-color);
    border-radius: 6px;
    cursor: pointer;
    position: relative;
    overflow: hidden;
    transition: var(--el-transition-duration-fast);
    height: 150px;
    width: 120px;
    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
  }

  .hj-avatar-uploader .el-upload:hover {
    border-color: var(--el-color-primary);
  }

  .el-icon.avatar-uploader-icon {
    font-size: 28px;
    color: #8c939d;
    width: 178px;
    height: 178px;
    text-align: center;
  }

  .avatar-editor {
    .tips {
      color: #8c939d;
      font-size: 12px;
      margin-top: 5px;
    }
  }
</style>
