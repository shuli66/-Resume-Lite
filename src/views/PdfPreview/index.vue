<template>
  <component :is="resumeBackgroundName" :key="refreshUuid" ref="html2Pdf">
    <div ref="htmlContentPdf" class="design-content">
      <component :is="custom" @content-height-change="contentHeightChange" />
    </div>
  </component>
</template>
<script lang="ts" setup>
  import { getTemplateInfoAsync } from '@/http/api/resume';
  import IDESIGNJSON from '@/interface/design';
  import IMPORT_JSON from '@/schema/import';
  import appStore from '@/store';
  import { closeGlobalLoading } from '@/utils/common';
  import { cloneDeep } from 'lodash';
  import { storeToRefs } from 'pinia';
  import custom from '@/template/custom/index.vue';
  import resumeBackgroundComponents from '@/utils/registerResumeBackgroundCom';
  import { applyTemplateVariant } from '@/utils/templateVariant';
  closeGlobalLoading();

  // store相关数据
  const { resumeJsonNewStore } = storeToRefs(appStore.useResumeJsonNewStore);
  const resumeBackgroundName = computed(() => {
    return resumeJsonNewStore.value.GLOBAL_STYLE.resumeBackgroundCom
      ? resumeBackgroundComponents[resumeJsonNewStore.value.GLOBAL_STYLE.resumeBackgroundCom]
      : resumeBackgroundComponents['RESUME_BACKGROUND_DEFAULT'];
  });

  const route = useRoute();
  let TEMPLATE_JSON: IDESIGNJSON;
  const { setUuid } = appStore.useUuidStore;
  const { refreshUuid } = storeToRefs(appStore.useUuidStore);
  const { changeResumeJsonData } = appStore.useResumeJsonNewStore;
  const { id, height } = route.query; // 模板id和模板名称
  console.log({ 'route-query': route.query });
  const setRenderReady = async (ready: boolean) => {
    await nextTick();
    (window as any).__RESUME_RENDER_READY__ = ready;
    document.body.dataset.resumeReady = ready ? 'true' : 'false';
  };
  const getResumeData = async () => {
    await setRenderReady(false);
    // 获取数据
    if (id) {
      try {
        const data = await getTemplateInfoAsync(id);
        if (data.status === 200) {
          TEMPLATE_JSON = data.data as IDESIGNJSON;
          if (!TEMPLATE_JSON.COMPONENTS?.length) {
            const fallbackTemplate = cloneDeep(IMPORT_JSON);
            TEMPLATE_JSON = applyTemplateVariant(
              fallbackTemplate as unknown as any,
              String(TEMPLATE_JSON.ID || id),
              TEMPLATE_JSON.NAME || TEMPLATE_JSON.TITLE
            ) as unknown as IDESIGNJSON;
          }
        } else {
          ElMessage.error('查询模板失败！');
          document.body.dataset.resumeReady = 'error';
          return;
        }
        changeResumeJsonData(TEMPLATE_JSON); // 更改store的数据
        setUuid();
        await setRenderReady(true);
      } catch (error) {
        console.error('PDF预览页加载简历失败:', error);
        document.body.dataset.resumeReady = 'error';
      }
    } else {
      document.body.dataset.resumeReady = 'error';
    }
  };
  getResumeData();

  // 监听内容元素高度变化，绘制分割线
  const htmlContentPdf = ref<any>(null);
  const html2Pdf = ref<any>(null); // 获取元素节点
  let observer: ResizeObserver | null = null;
  const resizeDOM = () => {
    observer = new ResizeObserver(async (entries: ResizeObserverEntry[]) => {
      // eslint-disable-next-line @typescript-eslint/no-unused-vars, no-unused-vars
      for (let entry of entries) {
        html2Pdf.value.$el.style.height = height; // 整个简历的高度
        htmlContentPdf.value.style.height = html2Pdf.value.$el.style.height;
      }
    });
    observer.observe(htmlContentPdf.value); // 监听元素
  };

  // 子组件内容高度发生变化---需要重新计算高度，触发resizeDOM
  const contentHeightChange = async () => {
    await nextTick();
    resizeDOM();
  };
</script>
<style lang="scss" scoped>
  .design {
    width: 820px;
    min-height: 1160px;
    display: flex;
    position: relative;
    margin: 0 auto;
    .design-content {
      font-family: v-bind(
        'resumeJsonNewStore.GLOBAL_STYLE.fontFamily ? resumeJsonNewStore.GLOBAL_STYLE.fontFamily : "微软雅黑"'
      );
    }
  }
</style>
