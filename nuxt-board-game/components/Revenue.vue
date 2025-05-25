<template>
  <div class="flex h-full w-full gap-5">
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
      <div class="w-1/3 pt-4">
        <hourly-rate />
      </div>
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
            v-for="item in filteredItems"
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

// Example data: in reality, this would come from an API
const allItems = [
  { id: 1, name: 'شطرنج', plays: 45, image: 'chess.png', playedAt: '2025-05-10' },
  { id: 2, name: 'پانتومیم', plays: 38, image: 'pantomime.png', playedAt: '2025-04-01' },
  { id: 3, name: 'دژ', plays: 120, image: 'castle.png', playedAt: '2024-12-22' },
  { id: 4, name: 'کدنیمز', plays: 110, image: 'codenames.png', playedAt: '2023-11-15' },
  { id: 5, name: 'ارباب حلقه‌ها', plays: 215, image: 'wingspan.png', playedAt: '2022-07-10' },
  { id: 6, name: 'شب مافیا', plays: 190, image: 'mafia.png', playedAt: '2021-09-01' },
]

// Controls which tab is active
const activeTab = ref('month')

// Utility functions
function isInLastMonth(dateStr) {
  const now = new Date()
  const played = new Date(dateStr)
  const oneMonthAgo = new Date(now)
  oneMonthAgo.setMonth(now.getMonth() - 1)
  return played >= oneMonthAgo
}

function isInLastYear(dateStr) {
  const now = new Date()
  const played = new Date(dateStr)
  const oneYearAgo = new Date(now)
  oneYearAgo.setFullYear(now.getFullYear() - 1)
  return played >= oneYearAgo
}

// Computed list based on the selected tab
const filteredItems = computed(() => {
  let filtered

  if (activeTab.value === 'month') {
    filtered = allItems.filter(item => isInLastMonth(item.playedAt))
  } else if (activeTab.value === 'year') {
    filtered = allItems.filter(item => isInLastYear(item.playedAt))
  } else {
    filtered = [...allItems] // all items for 'total'
  }

  // Sort by plays descending
  return filtered.sort((a, b) => b.plays - a.plays)
})

</script>
