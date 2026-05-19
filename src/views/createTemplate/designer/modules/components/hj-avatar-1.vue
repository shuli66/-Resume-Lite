<template>
  <div class="avatar-1-box" :style="avatar">
    <el-image
      v-if="avatarUrl"
      :fit="avatar.objectFit"
      :style="elImageStyle"
      :src="avatarUrl"
    />
    <img v-else :src="defaultImg" style="width: 100%; height: 100%" alt="touxiang" srcset="" />
  </div>
</template>
<script lang="ts" setup>
  import defaultAvatar from '@/assets/images/people.jpg';
  import { resolveFileUrl } from '@/utils/resolveFileUrl';
  import { IModule } from '@/views/createTemplate/types/IHJNewSchema';
  import { useGetCustomStyle } from '../../hooks/useGetCustomStyle';

  const props = defineProps<{
    module: IModule;
  }>();

  const defaultImg = defaultAvatar;

  // 头像
  const avatar = useGetCustomStyle(props.module, 'avatar');
  const avatarUrl = computed(() => resolveFileUrl(props.module?.dataSource?.avatar?.value));

  // 返回el-img样式
  const elImageStyle = computed(() => {
    return {
      width: '100%',
      height: '100%',
      borderTopLeftRadius: avatar?.value.borderTopLeftRadius,
      borderTopRightRadius: avatar?.value.borderTopRightRadius,
      borderBottomLeftRadius: avatar?.value.borderBottomLeftRadius,
      borderBottomRightRadius: avatar?.value.borderBottomRightRadius
    };
  });
</script>
