<template>
  <div class="template-card-list-box">
    <div v-for="item in templateList" :key="getTemplateId(item)" class="card-box-item">
      <template-card :card-data="item" @to-design="toDesign"> </template-card>
    </div>
  </div>
</template>
<script lang="ts" setup>
  import TemplateCard from '@/components/TemplateCard/TemplateCard.vue';
  import appStore from '@/store';
  import { ITempList } from '@/template/type';
  import { openGlobalLoading } from '@/utils/common';
  import { getTemplateId, isValidTemplateId } from '@/utils/templateId';

  defineProps<{
    templateList: Array<ITempList>;
  }>();

  const router = useRouter();
  const { resetResumeJson } = appStore.useCreateTemplateStore;
  const toDesign = (item: ITempList) => {
    const templateId = getTemplateId(item);
    if (!isValidTemplateId(templateId)) {
      ElMessage.error('模板数据异常，无法进入编辑器');
      return;
    }
    openGlobalLoading(); // 等待动画层
    resetResumeJson(); // 重置json数据
    router.push({
      path: '/designer',
      query: {
        id: templateId
      }
    });
  };
</script>
<style lang="scss" scoped>
  .template-card-list-box {
    display: flex;
    flex-wrap: wrap;
    padding: 30px 0 0 0;
    .card-box-item {
      &:not(:nth-child(4n)) {
        margin-right: 33px;
      }
    }
  }
</style>
