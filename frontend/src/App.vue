<template>
  <div class="app-container">
    <header class="app-header">
      <h1>工业视觉 — 人头计数系统</h1>
      <p class="subtitle">上传图片，自动检测并统计图中人数</p>
    </header>

    <main class="app-main">
      <ImageUploader @result="handleResult" />
    </main>

    <footer class="app-footer">
      <p>工业视觉课程设计</p>
    </footer>
  </div>
</template>

<script setup>
import ImageUploader from './components/ImageUploader.vue'

function handleResult(data) {
  // 可以在这里做全局处理，比如记录历史
  console.log('检测结果:', data)
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto,
    'Helvetica Neue', Arial, sans-serif;
  background: #f0f2f5;
  color: #333;
  min-height: 100vh;
}

.app-container {
  max-width: 780px;
  margin: 0 auto;
  padding: 40px 20px;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  text-align: center;
  margin-bottom: 40px;
}

.app-header h1 {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a2e;
  letter-spacing: 1px;
}

.subtitle {
  margin-top: 8px;
  font-size: 15px;
  color: #666;
}

.app-main {
  flex: 1;
}

.app-footer {
  text-align: center;
  margin-top: 40px;
  padding-top: 20px;
  border-top: 1px solid #e8e8e8;
  font-size: 13px;
  color: #999;
}
</style>
