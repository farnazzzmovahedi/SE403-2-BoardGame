import { ref, onMounted } from 'vue'
import { useAuth } from '~/composables/useAuth'
import { useRuntimeConfig } from '#app'
import { ElMessage } from 'element-plus'

export const usePopularItems = () => {
  const config = useRuntimeConfig()
  const { accessToken } = useAuth()
  const popularItems = ref([])
  const loading = ref(false)

  const fetchPopularItems = async () => {
    loading.value = true
    try {
      const token = accessToken.value || localStorage.getItem('accessToken')
      if (!token) {
        ElMessage.error('لطفاً ابتدا وارد شوید')
        return
      }

      const response = await fetch(`${config.public.apiBase}analytics/`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (!response.ok) {
        if (response.status === 401) {
          ElMessage.error('لطفاً دوباره وارد شوید')
          return
        }
        throw new Error('Failed to fetch data')
      }
      
      const data = await response.json()
      popularItems.value = data
    } catch (error) {
      console.error('Error fetching popular items:', error)
      ElMessage.error('خطا در دریافت اطلاعات')
    } finally {
      loading.value = false
    }
  }

  onMounted(() => {
    fetchPopularItems()
  })

  return {
    popularItems,
    loading
  }
} 