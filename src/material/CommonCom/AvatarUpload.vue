<!-- 数据配置、头像上传组件 -->
<template>
  <el-upload
    class="avatar-uploader"
    :action="uploadAddress()"
    :headers="{ Authorization: appStore.useTokenStore.token }"
    :show-file-list="false"
    :on-success="handleAvatarSuccess"
    :before-upload="beforeAvatarUpload"
    accept=".jpg,.jpeg,.png,.gif,.webp,.JPG,.JPEG,.PNG,.GIF,.WEBP"
  >
    <img v-if="imageUrl" :src="imageUrl" class="avatar" />
    <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
  </el-upload>
</template>
<script setup lang="ts">
  import { ElMessage } from 'element-plus';
  import CONFIG from '@/config';
  import type { UploadProps } from 'element-plus';
  import useDesignSelectModelItem from '@/hooks/material/useDesignSelectModelItem';
  import appStore from '@/store';
  import { resolveFileUrl } from '@/utils/resolveFileUrl';

  // 选中的模块
  const { modelItem } = useDesignSelectModelItem();
  const imageUrl = computed(() => resolveFileUrl(modelItem.data.avatar));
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
    modelItem.data.avatar = fileUrl;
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
