import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000, // Halcon 处理可能需要较长时间
})

export function uploadImage(file) {
  const form = new FormData()
  form.append('image', file)
  return api.post('/upload', form)
}
