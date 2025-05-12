<template>
  <div class="flex h-full w-full gap-10">
    <!-- Revenue Panel -->
    <div class="w-3/4">
      <el-card class="flex flex-col p-4 rounded-[40px] bg-black h-[80%] box-shadow-sm gap-40"
        style="border-radius: 40px; box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04)">
        <div class="flex items-center gap-2 text-gray-600">
          <Icon name="healthicons:low-income-level" class="w-10 h-10" />
          <h1 class="text-2xl font-semibold">درآمد کافه</h1>
        </div>
        <RevenueChart />
      </el-card>
    </div>

    <!-- Popular Panel -->
    <div class="w-1/5">
      <el-card class="flex flex-col h-full p-4"
        style="border-radius: 40px; box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04)">
        <div class="flex items-center gap-2 text-gray-600">
          <Icon name="fa6-solid:ranking-star" class="w-10 h-10" />
          <h1 class="text-2xl font-semibold">محبوب‌ترین‌ها</h1>
        </div>

        <div class="flex flex-col min-h-[500px] max-h-[500px] mt-6 gap-2 w-full overflow-auto">
          <PopularItem
            v-for="item in popularItems"
            :key="item.id"
            :item="item"
          />
        </div>

        <div class="flex justify-center gap-1 text-md text-gray-600 mt-4">
          <button
            v-for="tab in [['month', 'ماه'], ['year', 'سال'], ['total', 'کلی']]"
            :key="tab[0]"
            @click="activeTab = tab[0]"
            :class="[
              'flex justify-center rounded-[10px] w-[60px] h-[30px] transition-all duration-250',
              activeTab === tab[0] ? 'bg-gray-300 font-bold' : 'hover:bg-gray-200'
            ]"
          >
            <span>{{ tab[1] }}</span>
          </button>
        </div>
      </el-card>
    </div>
  </div>
</template>
<script setup>
import { ref, computed } from 'vue'
import RevenueChart from '@/components/RevenueChart.vue'
import PopularItem from '@/components/PopularItem.vue'

// Active tab: 'month', 'year', or 'total'
const activeTab = ref('month')

// Sample data for each tab (can be replaced with real API data)
const itemsByTab = {
  month: [
    { id: 1, name: 'شطرنج', plays: 45, image: 'chess.png' },
    { id: 2, name: 'پانتومیم', plays: 38, image: 'pantomime.png' },
  ],
  year: [
    { id: 3, name: 'دژ', plays: 120, image: 'castle.png' },
    { id: 4, name: 'کدنیمز', plays: 110, image: 'codenames.png' },
  ],
  total: [
    { id: 5, name: 'ارباب حلقه‌ها', plays: 215, image: 'wingspan.png' },
    { id: 6, name: 'شب مافیا', plays: 190, image: 'mafia.png' },
  ],
}

const popularItems = computed(() => itemsByTab[activeTab.value])
</script>