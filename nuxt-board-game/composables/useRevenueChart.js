import { ref, computed } from 'vue'
import { useAuth } from '~/composables/useAuth'
import { useRuntimeConfig } from '#app'
import { ElMessage } from 'element-plus'

export const useRevenueChart = () => {
  const config = useRuntimeConfig()
  const { accessToken } = useAuth()

  const dateRange = ref([
    '2024-01-01',
    '2024-12-31'
  ])
  const periodType = ref('weekly')
  const chartData = ref(null)
  const loading = ref(false)

  const handleDateChange = (newValue) => {
    if (newValue && newValue.length === 2) {
      const startDate = new Date(newValue[0])
      const endDate = new Date(newValue[1])
      
      startDate.setHours(0, 0, 0, 0)
      endDate.setHours(23, 59, 59, 999)
      
      dateRange.value = [
        startDate.toISOString(),
        endDate.toISOString()
      ]
      fetchData()
    }
  }

  const fetchData = async () => {
    if (!dateRange.value?.[0] || !dateRange.value?.[1]) return
    
    loading.value = true
    try {
      const token = accessToken.value || localStorage.getItem('accessToken')
      if (!token) {
        ElMessage.error('لطفاً ابتدا وارد شوید')
        return
      }

      const response = await fetch(`${config.public.apiBase}analytics/invoice/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          start_date: dateRange.value[0],
          end_date: dateRange.value[1],
          period_type: periodType.value
        })
      })

      if (!response.ok) {
        if (response.status === 401) {
          ElMessage.error('لطفاً دوباره وارد شوید')
          return
        }
        throw new Error('Failed to fetch data')
      }
      
      const data = await response.json()
      
      chartData.value = {
        labels: data.map(item => item.label),
        datasets: [
          {
            label: 'درآمد',
            data: data.map(item => item.total_amount),
            fill: false,
            borderColor: '#3B82F6',
            tension: 0.4,
            pointBackgroundColor: '#fff',
            pointBorderColor: '#3B82F6',
            pointRadius: 5,
            pointHoverRadius: 6,
          },
        ],
      }
    } catch (error) {
      console.error('Error fetching chart data:', error)
      ElMessage.error('خطا در دریافت اطلاعات')
    } finally {
      loading.value = false
    }
  }

  const totalRevenue = computed(() => {
    if (!chartData.value) return 0
    return chartData.value.datasets[0].data.reduce((sum, value) => sum + value, 0)
  })

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        display: false,
      },
      tooltip: {
        backgroundColor: '#ffffff',
        titleColor: '#000000',
        bodyColor: '#000000',
        borderColor: '#ddd',
        borderWidth: 1,
        padding: 10,
        cornerRadius: 10,
        displayColors: false,
      },
    },
    scales: {
      y: {
        display: true,
        grid: {
          display: true,
          color: '#e5e7eb',
          drawBorder: false,
        },
        ticks: {
          display: false,
        },
      },
      x: {
        grid: {
          display: false,
        },
        ticks: {
          font: {
            family: 'Vazirmatn, sans-serif',
          },
          color: '#6b7280',
        },
      },
    },
  }

  // Initial data fetch
  fetchData()

  return {
    dateRange,
    periodType,
    chartData,
    loading,
    totalRevenue,
    chartOptions,
    handleDateChange,
    fetchData
  }
} 