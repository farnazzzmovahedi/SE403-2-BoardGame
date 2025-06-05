<template>
  <div>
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
  </div>
</template>

<script setup>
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
import { useRevenueChart } from '~/composables/useRevenueChart'

ChartJS.register(LineElement, PointElement, CategoryScale, LinearScale, Tooltip, Legend)

const {
  dateRange,
  periodType,
  chartData,
  loading,
  totalRevenue,
  chartOptions,
  handleDateChange,
  fetchData
} = useRevenueChart()
</script>

<style scoped>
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