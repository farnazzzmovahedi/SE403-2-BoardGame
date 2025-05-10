<template>
  <div class="flex h-full w-full gap-14">
    <!-- Revenue Panel -->
    <div class="relative w-[70%] h-100">
    <el-card class="flex" style="border-radius: 40px;">
      <div class="flex items-center gap-1 whitespace-nowrap text-gray-600">
        <Icon name="healthicons:low-income-level" class=" w-10 h-10 mb-5" />
        <h1 class="text-2xl font-bold mb-6">درآمد کافه</h1>
      </div>
      <!-- Chart placeholder -->
      <div class="relative h-full w-full">
        <RevenueChart />
      </div>
    </el-card>
    </div>

    <!-- Popular Panel -->
    <div class="relative w-[25%] h-100">
    <el-card class="relative w-full h-full" style="border-radius: 40px;">
      <h1 class="text-xl font-bold mb-6">محبوب‌ترین‌ها</h1>
      <div class="flex flex-col gap-4">

      </div>
      <div class="flex justify-around text-sm text-gray-600">
        <span>ماه</span>
        <span>سال</span>
        <span>کلی</span>
      </div>
    </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
</script>
