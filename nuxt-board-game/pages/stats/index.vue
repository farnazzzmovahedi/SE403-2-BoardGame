<template>  
    <div class="flex h-full w-full gap-5 mx-auto">
      <!-- Revenue Panel -->
      <div class="w-3/4">
        <el-card class="flex flex-col rounded-[40px] h-[80%] box-shadow-sm gap-40"
          style=" border-radius: 40px; box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04)">
            <!-- Header -->
    <div class="flex items-center gap-2 text-gray-600 m-3">
      <Icon name="healthicons:low-income-level" class="w-[32px] h-[32px]" />
      <h1 class="text-xl font-semibold">درآمد کافه</h1>
    </div>
          <RevenueChart />
        </el-card>
        <div class="w-1/3 pt-4">
          <hourly-rate />
        </div>
      </div>

      <!-- Popular Panel -->
      <div class="w-1/5">
        <PopularItems />
      </div>
    </div>
</template>

<script setup>
import RevenueChart from '@/components/RevenueChart.vue'
import PopularItems from '@/components/PopularItems.vue'
</script>

<style scoped>
.rtl {
  direction: rtl;
}
</style>
/style>
