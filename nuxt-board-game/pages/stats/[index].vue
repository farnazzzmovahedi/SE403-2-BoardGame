<template>  <div class="container mx-auto ">
    <div class="flex h-full w-full gap-5">
      <!-- Revenue Panel -->
      <div class="w-3/4">
        <el-card class="flex flex-col p-4 rounded-[40px] h-[80%] box-shadow-sm gap-40"
          style="border-radius: 40px; box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04)">
            <Icon name="healthicons:low-income-level" class="w-10 h-10 flex items-center gap-2 text-gray-600" />
            <h1 class="text-2xl font-semibold">درآمد کافه</h1>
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
  </div>
</template>

<script setup>
import RevenueChart from '@/components/stats/RevenueChart.vue'
import PopularItems from '@/components/stats/PopularItems.vue'
</script>

<style scoped>
.rtl {
  direction: rtl;
}
</style>
/style>
