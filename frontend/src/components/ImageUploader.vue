<template>
  <div class="uploader">
    <!-- 拖拽上传区 -->
    <div
      class="drop-zone"
      :class="{ 'drag-over': dragging, 'has-image': previewUrl }"
      @dragenter.prevent="onDragEnter"
      @dragover.prevent="onDragOver"
      @dragleave.prevent="onDragLeave"
      @drop.prevent="onDrop"
      @click="selectFile"
    >
      <template v-if="!previewUrl">
        <div class="upload-icon">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#409eff" stroke-width="1.5">
            <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
            <polyline points="17 8 12 3 7 8" />
            <line x1="12" y1="3" x2="12" y2="15" />
          </svg>
        </div>
        <p class="drop-text">拖拽图片到此处，或点击选择</p>
        <p class="drop-hint">支持 JPG / PNG / BMP / TIFF</p>
      </template>

      <img v-else :src="previewUrl" alt="预览" class="preview" />
    </div>

    <!-- 隐藏的文件选择器 -->
    <input
      ref="fileInput"
      type="file"
      accept="image/jpeg,image/png,image/bmp,image/tiff"
      style="display: none"
      @change="onFileSelected"
    />

    <!-- 操作按钮 -->
    <div v-if="previewUrl" class="actions">
      <button class="btn btn-outline" @click="reset">重新选择</button>
      <button
        class="btn btn-primary"
        :disabled="uploading"
        @click="submit"
      >
        {{ uploading ? '处理中...' : '开始检测' }}
      </button>
    </div>

    <!-- 进度 / 状态 -->
    <div v-if="uploading" class="status loading">
      <div class="spinner"></div>
      <span>Halcon 正在处理，请稍候...</span>
    </div>

    <!-- 结果展示 -->
    <div v-if="result" class="result" :class="result.success ? 'success' : 'error'">
      <template v-if="result.success">
        <div class="result-icon">&#10003;</div>
        <div class="result-body">
          <p class="result-count">
            检测人数：<strong>{{ result.head_count }}</strong>
          </p>
          <p class="result-path">
            图片路径：<code>{{ result.local_path }}</code>
          </p>
        </div>
      </template>
      <template v-else>
        <div class="result-icon fail">&#10007;</div>
        <p class="result-count">{{ result.message }}</p>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { uploadImage } from '../api/index.js'

const emit = defineEmits(['result'])

const fileInput = ref(null)
const file = ref(null)
const previewUrl = ref('')
const uploading = ref(false)
const result = ref(null)
const dragging = ref(false)

function selectFile() {
  fileInput.value?.click()
}

function onFileSelected(e) {
  const f = e.target.files?.[0]
  if (f) setFile(f)
}

function onDragEnter() {
  dragging.value = true
}
function onDragOver() {
  dragging.value = true
}
function onDragLeave() {
  dragging.value = false
}
function onDrop(e) {
  dragging.value = false
  const f = e.dataTransfer?.files?.[0]
  if (f) setFile(f)
}

function setFile(f) {
  const validTypes = ['image/jpeg', 'image/png', 'image/bmp', 'image/tiff']
  if (!validTypes.includes(f.type)) {
    alert('不支持的图片格式，请上传 JPG/PNG/BMP/TIFF')
    return
  }
  file.value = f
  previewUrl.value = URL.createObjectURL(f)
  result.value = null
}

async function submit() {
  if (!file.value) return
  uploading.value = true
  result.value = null

  try {
    const res = await uploadImage(file.value)
    result.value = res.data
    emit('result', res.data)
  } catch (err) {
    result.value = {
      success: false,
      message: err.response?.data?.message || '请求失败，请检查后端服务',
    }
  } finally {
    uploading.value = false
  }
}

function reset() {
  file.value = null
  previewUrl.value = ''
  result.value = null
  if (fileInput.value) fileInput.value.value = ''
}
</script>

<style scoped>
.drop-zone {
  border: 2px dashed #c0c4cc;
  border-radius: 12px;
  padding: 48px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.25s;
  background: #fafafa;
}

.drop-zone:hover,
.drop-zone.drag-over {
  border-color: #409eff;
  background: #ecf5ff;
}

.drop-zone.has-image {
  padding: 8px;
  border-style: solid;
  border-color: #409eff;
  background: #fff;
  cursor: default;
}

.upload-icon {
  margin-bottom: 12px;
}

.drop-text {
  font-size: 16px;
  color: #333;
}

.drop-hint {
  margin-top: 6px;
  font-size: 13px;
  color: #999;
}

.preview {
  max-width: 100%;
  max-height: 400px;
  border-radius: 8px;
  display: block;
  margin: 0 auto;
}

.actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 20px;
}

.btn {
  padding: 10px 28px;
  border-radius: 8px;
  font-size: 15px;
  cursor: pointer;
  border: none;
  transition: 0.2s;
}

.btn-primary {
  background: #409eff;
  color: #fff;
}
.btn-primary:hover:not(:disabled) {
  background: #337ecc;
}
.btn-primary:disabled {
  background: #a0cfff;
  cursor: not-allowed;
}

.btn-outline {
  background: #fff;
  color: #666;
  border: 1px solid #dcdfe6;
}
.btn-outline:hover {
  color: #409eff;
  border-color: #409eff;
}

.status {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-top: 20px;
  font-size: 14px;
  color: #666;
}

.spinner {
  width: 20px;
  height: 20px;
  border: 2px solid #e0e0e0;
  border-top-color: #409eff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.result {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  margin-top: 24px;
  padding: 18px 22px;
  border-radius: 10px;
}

.result.success {
  background: #f0f9eb;
  border: 1px solid #b7eb8f;
}

.result.error {
  background: #fef0f0;
  border: 1px solid #fbc4c4;
}

.result-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #67c23a;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.result-icon.fail {
  background: #f56c6c;
}

.result-body {
  flex: 1;
}

.result-count {
  font-size: 20px;
  color: #333;
}

.result-count strong {
  font-size: 28px;
  color: #67c23a;
  margin: 0 4px;
}

.result-path {
  margin-top: 6px;
  font-size: 13px;
  color: #888;
  word-break: break-all;
}

.result-path code {
  background: #f5f5f5;
  padding: 2px 6px;
  border-radius: 3px;
  font-size: 12px;
}
</style>
