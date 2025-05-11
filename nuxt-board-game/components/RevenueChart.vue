<template>
  <!-- Total Revenue -->
  <div class="flex items-center justify-between text-lg font-semibold text-gray-700 my-4">
    <!-- Right: Date Picker -->
    <div>
    <el-date-picker
      v-model="dateRange"
      type="monthrange"
      :unlink-panels="false"
      range-separator="تا"
      start-placeholder="از"
      end-placeholder="تا"
      format="DD/MM/YY"
      size="small"
      editable="false"
      class=" text-sm minimal-datepicker"
    />
    </div>
    

    <!-- Left: Total Revenue Text -->
    <div class="text-right">
      مجموع : {{ totalRevenue.toLocaleString() }} تومان
    </div>
  </div>

  <!-- Chart -->
  <div class="pb-4 w-full h-80 flex items-center justify-center">
    <Line :data="filteredChartData" :options="chartOptions" />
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

ChartJS.register(LineElement, PointElement, CategoryScale, LinearScale, Tooltip, Legend)

const allData = [
  { date: '2023-01-01', value: 3200 },
  { date: '2023-02-01', value: 3200 },
  { date: '2023-03-01', value: 3200 },
  { date: '2023-04-01', value: 3200 },
  { date: '2023-05-01', value: 2900 },
  { date: '2023-06-01', value: 3500 },
  { date: '2023-07-01', value: 4200 },
  { date: '2023-08-01', value: 2000 },
  { date: '2023-09-01', value: 3100 },
  { date: '2023-10-01', value: 3000 },
  { date: '2023-11-01', value: 3000 },
  { date: '2023-12-01', value: 2000 }
]

const dateRange = ref([
  new Date('2023-01-01'),
  new Date('2023-12-01'),
])

const filteredData = computed(() =>
  allData.filter((entry) => {
    const entryDate = new Date(entry.date)
    return (
      entryDate >= dateRange.value[0] && entryDate <= dateRange.value[1]
    )
  })
)

const filteredChartData = computed(() => ({
  labels: filteredData.value.map((d) =>
    new Date(d.date).toLocaleDateString('fa-IR', { year: 'numeric', month: 'short' })
  ),
  datasets: [
    {
      label: 'درآمد',
      data: filteredData.value.map((d) => d.value),
      fill: false,
      borderColor: '#3B82F6',
      tension: 0.4,
      pointBackgroundColor: '#fff',
      pointBorderColor: '#3B82F6',
      pointRadius: 5,
      pointHoverRadius: 6,
    },
  ],
}))

const totalRevenue = computed(() =>
  filteredData.value.reduce((sum, item) => sum + item.value, 0)
)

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
    color: '#e5e7eb', // light gray grid lines
    drawBorder: false,
  },
  ticks: {
    display: false, // ✅ Hide y-axis labels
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
</script>

<style scoped>
.rtl {
  direction: rtl;
}
</style>
