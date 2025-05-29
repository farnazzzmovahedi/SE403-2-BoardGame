<template>
  <!-- Total Revenue -->
  <div class="flex justify-between text-lg font-semibold text-gray-700 my-4">
    <!-- Right: Date Picker and Period Type -->
    <div class="flex gap-4">
      <DatePicker
        v-model="dateRange"
        mode="range"
        :column="2"
        placeholder="تاریخ را انتخاب کنید"
        class="!rounded-xl border border-gray-300 text-[#606266] !h-10 w-full pl-3"
        @update:model-value="handleDateChange"
        format="YYYY/MM/DD"
        locale="fa"
        :model-config="{ type: 'string', mask: 'YYYY/MM/DD' }"
        :min-date="new Date('2020-01-01')"
        :max-date="new Date('2030-12-31')"
        :enable-time-picker="false"
        :auto-apply="true"
        :show-week-numbers="false"
        :enable-year-overlay="true"
        :enable-month-overlay="true"
        :year-range="[2020, 2030]"
        :shortcuts="[
          {
            label: 'امسال',
            value: () => {
              const now = new Date()
              return [new Date(now.getFullYear(), 0, 1), new Date(now.getFullYear(), 11, 31)]
            }
          },
          {
            label: 'سال گذشته',
            value: () => {
              const now = new Date()
              return [new Date(now.getFullYear() - 1, 0, 1), new Date(now.getFullYear() - 1, 11, 31)]
            }
          },
          {
            label: '۶ ماه گذشته',
            value: () => {
              const now = new Date()
              return [new Date(now.getFullYear(), now.getMonth() - 6, 1), now]
            }
          }
        ]"
      >
        <template #icon> </template>
      </DatePicker>

      <select 
        v-model="periodType" 
        class="rounded-xl border border-gray-300 text-[#606266] h-10 px-3"
        @change="fetchData"
      >
        <option value="weekly">هفتگی</option>
        <option value="monthly">ماهانه</option>
        <option value="yearly">سالانه</option>
      </select>
    </div>

    <!-- Left: Total Revenue Text -->
    <div class="text-right">
      مجموع : {{ totalRevenue.toLocaleString() }} تومان
    </div>
  </div>

  <!-- Chart -->
  <div class="pb-4 h-[370px] flex items-center justify-center">
    <Line v-if="chartData" :data="chartData" :options="chartOptions" />
    <div v-else-if="loading" class="text-gray-500">در حال بارگذاری...</div>
    <div v-else class="text-red-500">خطا در دریافت اطلاعات</div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  LineElement,
  PointElement,
  CategoryScale,
  LinearScale,
  Tooltip,
  Legend,
} from 'chart.js'
import { ElDatePicker } from 'element-plus'
import { useAuth } from '~/composables/useAuth'
import { useRuntimeConfig } from '#app'
import { ElMessage } from 'element-plus'

ChartJS.register(LineElement, PointElement, CategoryScale, LinearScale, Tooltip, Legend)

const config = useRuntimeConfig()
const { accessToken } = useAuth()

// Initialize date range with proper format
const dateRange = ref([
  '2024-01-01',
  '2024-12-31'
])

const periodType = ref('weekly')
const chartData = ref(null)
const loading = ref(false)

const handleDateChange = (newValue) => {
  if (newValue && newValue.length === 2) {
    // Convert the dates to ISO format with time
    const startDate = new Date(newValue[0])
    const endDate = new Date(newValue[1])
    
    // Set start date to beginning of day (00:00:00)
    startDate.setHours(0, 0, 0, 0)
    // Set end date to end of day (23:59:59)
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
</script>

<style scoped>
.rtl {
  direction: rtl;
}

.pdp {
  --primary-color: rgba(0, 168, 150, 1);
  --secondary-color: rgb(134, 219, 211);
  --in-range-background: #c9f1fb;
  --radius: 0.25rem;
  --text-color: #495057;
  --hover-color: #000;
  --background: #fff;
  --border-color: #ced4da;
  --z-index: 1000;
  --disabled-opacity: 0.3;
  --icon-background: #e9ecef;
  --overlay-color: transparent;
  --main-box-shadow: 1px 1px 8px 1px rgba(116, 116, 116, 0.5);
  --day-dimensions: 2.08rem;
  --time-scale: 1;
}
</style>
