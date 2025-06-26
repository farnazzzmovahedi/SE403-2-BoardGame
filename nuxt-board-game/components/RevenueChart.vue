<template>
    <!-- Total Revenue -->
    <div class="z-10 px-8 flex justify-between text-lg font-semibold text-gray-700">
      <!-- Right: Date Picker and Period Type -->
      <div class="flex gap-1">
        <DatePicker
          v-model="dateRange"
          mode="range"
          :column="2"
          color="primary"
          locale="fa,en"
          placeholder="تاریخ را انتخاب کنید"
          class="!rounded-xl text-[#606266] !h-10 w-full pl-3  transition-colors duration-200 hover:bg-gray-50 border border-[#DCDFE6] focus:outline-none focus:ring-2 focus:ring-primary/20"
          @update:model-value="handleDateChange"
          shortcut
          modal
        >
          <template #icon> </template>
        </DatePicker>

        <el-select
          v-model="periodType"
          class="!h-10 !w-[100px]"
          @change="fetchData"
        >
          <el-option value="weekly" label="هفتگی" />
          <el-option value="monthly" label="ماهانه" />
          <el-option value="yearly" label="سالانه" />
        </el-select>
      </div>

      <!-- Left: Total Revenue Text -->
      <div class="text-right flex gap-2 items-center justify-center">
      <Icon name="streamline:money-cash-coins-stack-accounting-billing-payment-stack-cash-coins-currency-money-finance" size="20"></Icon>
        مجموع درآمد :  {{ Math.round(totalRevenueDiscounted).toLocaleString('fa-IR').replace(',', '') }} تومان
      </div>
    </div>

    <!-- Chart -->
    <div class="relative !w-full h-[79%] flex-1 pb-5 pt-2 flex items-center justify-center min-h-[60%] ">
      <Line v-if="chartData" :data="chartData" :options="chartOptions" />
      <div v-else-if="loading" class="text-gray-500">در حال بارگذاری...</div>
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
import { useRevenueChart } from '~/composables/useRevenueChart'
import { ElSelect, ElOption } from 'element-plus'
import { nextTick } from 'vue'

onMounted(async () => {
  await fetchData()
  await nextTick()
  window.dispatchEvent(new Event('resize'))
})

ChartJS.register(LineElement, PointElement, CategoryScale, LinearScale, Tooltip, Legend)

const {
  dateRange,
  periodType,
  chartData,
  loading,
  totalRevenue,
  totalRevenueDiscounted,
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