<template>
  <div class="flex h-full w-full p-6">
    <!-- Revenue Panel -->
    <div class="w-full">
      <el-card class="rounded-[40px] p-6 h-[80%] w-[70%]" style="border-radius: 40px; box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04)">
        <div class="flex items-center gap-2 text-gray-600 mb-4">
          <Icon name="healthicons:low-income-level" class="w-10 h-10" />
          <h1 class="text-2xl font-bold">درآمد کافه</h1>
        </div>

        <RevenueChart />
      </el-card>
    </div>
  </div>
</template>

<script setup>

</script>
