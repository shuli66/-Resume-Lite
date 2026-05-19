<template>
  <div class="index-page">
    <nav-bar bg-color="#fff" font-color="green" icon-color="green" />

    <section class="hero">
      <div class="hero-copy">
        <span class="eyebrow">猫步简历</span>
        <h1>专注做简历</h1>
        <p>只保留模板选择、在线编辑、我的简历和导出预览，减少干扰，直接开始制作。</p>
        <div class="hero-actions">
          <el-button type="primary" size="large" @click="router.push('/template')">选择模板</el-button>
          <el-button size="large" @click="router.push('/resume')">我的简历</el-button>
        </div>
      </div>
      <div class="hero-card">
        <div class="hero-stat">
          <strong>模板创建</strong>
          <span>选中模板后直接进入编辑器</span>
        </div>
        <div class="hero-stat">
          <strong>自动保存</strong>
          <span>编辑中的简历会保存到本地数据库</span>
        </div>
        <div class="hero-stat">
          <strong>一键导出</strong>
          <span>支持 PDF、PNG、JSON 预览导出</span>
        </div>
      </div>
    </section>

    <template-select />
  </div>
</template>

<script setup lang="ts">
  import NavBar from '@/components/NavBar/NavBar.vue';
  import TemplateSelect from './components/TemplateSelect.vue';

  const router = useRouter();
</script>

<style lang="scss" scoped>
  .index-page {
    min-height: 100vh;
    background:
      radial-gradient(circle at top left, rgba(46, 204, 113, 0.14), transparent 30%),
      linear-gradient(180deg, #f8fbf8 0%, #eef5f1 100%);
  }

  .hero {
    width: min(1280px, calc(100vw - 48px));
    margin: 32px auto 24px;
    display: grid;
    grid-template-columns: 1.2fr 0.8fr;
    gap: 24px;
    align-items: stretch;
  }

  .hero-copy,
  .hero-card {
    background: rgba(255, 255, 255, 0.92);
    border: 1px solid rgba(17, 24, 39, 0.06);
    border-radius: 24px;
    box-shadow: 0 18px 60px rgba(31, 41, 55, 0.08);
  }

  .hero-copy {
    padding: 48px;

    .eyebrow {
      display: inline-flex;
      padding: 6px 12px;
      border-radius: 999px;
      background: #e8f7ee;
      color: #2f7d4c;
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.08em;
    }

    h1 {
      margin: 18px 0 12px;
      font-size: 52px;
      line-height: 1.05;
      color: #111827;
    }

    p {
      max-width: 560px;
      margin: 0;
      font-size: 17px;
      line-height: 1.7;
      color: #4b5563;
    }
  }

  .hero-actions {
    display: flex;
    gap: 12px;
    margin-top: 28px;
  }

  .hero-card {
    padding: 24px;
    display: grid;
    gap: 16px;
    background:
      linear-gradient(145deg, rgba(255, 255, 255, 0.96), rgba(244, 248, 245, 0.96)),
      linear-gradient(120deg, #dff5e8, transparent);
  }

  .hero-stat {
    padding: 20px;
    border-radius: 18px;
    background: #fff;
    border: 1px solid rgba(47, 125, 76, 0.08);

    strong {
      display: block;
      margin-bottom: 8px;
      font-size: 18px;
      color: #1f2937;
    }

    span {
      color: #6b7280;
      line-height: 1.6;
    }
  }

  @media (max-width: 960px) {
    .hero {
      grid-template-columns: 1fr;
    }

    .hero-copy {
      padding: 32px 24px;

      h1 {
        font-size: 40px;
      }
    }
  }
</style>
