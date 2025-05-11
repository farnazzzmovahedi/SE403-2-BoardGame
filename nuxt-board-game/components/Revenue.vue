<template>
  <div class="flex h-full w-full gap-10">
    <!-- Revenue Panel -->
    <div class="w-3/4">
      <el-card class="flex flex-col p-4 rounded-[40px] bg-black h-[80%] box-shadow-sm gap-40" style="border-radius: 40px; box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04)">
        <div class="flex items-center gap-2 text-gray-600">
          <Icon name="healthicons:low-income-level" class="w-10 h-10" />
          <h1 class="text-2xl font-semibold">درآمد کافه</h1>
        </div>

        <RevenueChart />
      </el-card>
    </div>
    <!-- Popular Panel -->
    <div class="w-1/4">
    <el-card class="flex flex-col  h-full p-4" style="border-radius: 40px; box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04)">
        <div class="flex items-center gap-2 text-gray-600">
          <Icon name="fa6-solid:ranking-star" class="w-10 h-10" />
          <h1 class="text-2xl font-semibold">محبوب ترین‌ها</h1>
        </div>
        <div class="flex flex-col mt-6 gap-6 w-full overflow-auto h-full">
        <PopularItem v-for="i in 5" :key="i" />
        </div>
      <div class="flex justify-center gap-6 text-sm  text-gray-600">
        <button>
        <span>ماه</span>
        </button>
        <button>
        <span>سال</span>
        </button>
        <button>
        <span>کلی</span>
        </button>
      </div>
    </el-card>
  </div>
  </div>
</template>

<script setup>

</script>
