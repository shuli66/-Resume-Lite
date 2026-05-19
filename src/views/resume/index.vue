<template>
  <div class="resume-page">
    <div class="page-header">
      <div>
        <h1>我的简历</h1>
        <p>继续编辑、删除或导出你已经保存的简历。</p>
      </div>
      <el-button type="primary" @click="router.push('/template')">新建简历</el-button>
    </div>

    <div v-if="loading" class="loading-box">
      <el-skeleton :rows="8" animated />
    </div>

    <div v-else class="resume-list">
      <resume-card
        v-for="item in resumeList"
        :key="item.ID"
        :card-data="item"
        type="old"
        @delete="deleteResume"
      />
      <no-data-vue v-if="!resumeList.length" />
    </div>

    <Pagination
      v-if="total > limit"
      :limit="limit"
      :total="total"
      :current-page="currentPage"
      @handle-current-change="handleCurrentChange"
    />
  </div>
</template>

<script lang="ts" setup>
  import Pagination from '@/components/Pagination/pagination.vue';
  import NoDataVue from '@/components/NoData/NoData.vue';
  import ResumeCard from '@/views/person/myResume/components/ResumeCard.vue';
  import { deleteUserResumeAsync, getUserResumeListAsync } from '@/http/api/resume';

  const router = useRouter();
  const loading = ref(true);
  const resumeList = ref<any[]>([]);
  const page = ref(1);
  const limit = ref(8);
  const total = ref(0);
  const currentPage = ref(1);

  const loadResumes = async () => {
    loading.value = true;
    try {
      const data = await getUserResumeListAsync({
        page: page.value,
        limit: limit.value
      });
      if (data.status === 200) {
        resumeList.value = data.data.list || [];
        total.value = data.data.page?.count || data.data.total || 0;
        currentPage.value = data.data.page?.currentPage || page.value;
      } else {
        ElMessage.error(data.message || '获取简历列表失败');
      }
    } finally {
      loading.value = false;
    }
  };

  const deleteResume = async (id: string) => {
    const data = await deleteUserResumeAsync(id);
    if (data.status === 200) {
      ElMessage.success('删除成功');
      if (resumeList.value.length === 1 && page.value > 1) {
        page.value -= 1;
      }
      await loadResumes();
      return;
    }
    ElMessage.error(data.message || '删除失败');
  };

  const handleCurrentChange = (nextPage: number) => {
    page.value = nextPage;
    loadResumes();
  };

  loadResumes();
</script>

<style lang="scss" scoped>
  .resume-page {
    width: min(1280px, calc(100vw - 48px));
    margin: 24px auto 48px;
  }

  .page-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 24px;

    h1 {
      margin: 0 0 8px;
      font-size: 28px;
      color: #1f2937;
    }

    p {
      margin: 0;
      color: #6b7280;
    }
  }

  .resume-list {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 24px;
  }

  .loading-box {
    padding: 16px 0;
  }
</style>
