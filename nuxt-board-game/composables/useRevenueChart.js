import { ref, computed } from 'vue'
import { useAuth } from '~/composables/useAuth'
import { useRuntimeConfig } from '#app'
import { ElMessage } from 'element-plus'

const persianMonths = {
  '01': 'فروردین',
  '02': 'اردیبهشت',
  '03': 'خرداد',
  '04': 'تیر',
  '05': 'مرداد',
  '06': 'شهریور',
  '07': 'مهر',
  '08': 'آبان',
  '09': 'آذر',
  '10': 'دی',
  '11': 'بهمن',
  '12': 'اسفند'
}

const toPersianNumber = (str) => {
  const persianDigits = ['۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹']
  return str.toString().replace(/[0-9]/g, (w) => persianDigits[+w])
}

const formatMonthlyLabel = (label) => {
  const [year, month] = label.split(' / ')
  return `${persianMonths[month]} ${toPersianNumber(year)}`
}

export const useRevenueChart = () => {
  const config = useRuntimeConfig()
  const { accessToken } = useAuth()

  const dateRange = ref([
    '2025-01-01',
    '2025-12-31'
  ])
  const periodType = ref('monthly')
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
      
      // Handle the Swagger example structure with 'reports' array
      const reports = data.reports || []
      
      chartData.value = {
        labels: reports.map(item => {
          if (periodType.value === 'monthly') {
            return formatMonthlyLabel(item.label)
          } else if (periodType.value === 'weekly') {
            const [start, end] = item.label.split(' - ')
            return `${toPersianNumber(start)} تا ${toPersianNumber(end)}`
          } else {
            return item.label.replace('سال ', 'سال ').replace(/\d+/g, toPersianNumber)
          }
        }),
        datasets: [
          {
            label: 'درآمد کل',
            data: reports.map(item => item.total_amount || 0),
            fill: false,
            borderColor: '#4072EE',
            tension: 0.4,
            pointBackgroundColor: '#fff',
            pointBorderColor: '#4072EE',
            pointRadius: 2,
            pointHoverRadius: 5,
          },
          {
            label: 'درآمد با تخفیف',
            data: reports.map(item => item.total_amount_discounted || 0),
            fill: false,
            borderColor: '#E5E9F2',
            tension: 0.4,
            pointRadius: 1.5,    
            pointHoverRadius: 5,
          },
        ],
      }

      // Store grand_total for computed properties
      chartData.value.grand_total = data.grand_total || { total_amount: 0, total_amount_discounted: 0 }

    } catch (error) {
      console.error('Error fetching chart data:', error)
      chartData.value = null
    } finally {
      loading.value = false
    }
  }

  const totalRevenue = computed(() => {
    if (!chartData.value || !chartData.value.grand_total) return 0
    return chartData.value.grand_total.total_amount || 0
  })

  const totalRevenueDiscounted = computed(() => {
    if (!chartData.value || !chartData.value.grand_total) return 0
    return chartData.value.grand_total.total_amount_discounted || 0
  })

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        display: true,
        position: 'top',
        align: 'end',
        labels: {
          usePointStyle: true,
          pointStyle: 'circle',        
          boxWidth: 10,              
          font: {
            family: 'Kalameh, sans-serif'
          },
          color: '#333'                  
        }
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
        callbacks: {
          label: function(context) {
            return Math.round(context.raw).toLocaleString('fa-IR').replace(/\u066C/g, '\u00A0') + ' تومان';
          }
        },
        titleFont: {
          family: 'Kalameh, sans-serif'
        },
        bodyFont: {
          family: 'Kalameh, sans-serif'
        }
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
    totalRevenueDiscounted,
    chartOptions,
    handleDateChange,
    fetchData
  }
}