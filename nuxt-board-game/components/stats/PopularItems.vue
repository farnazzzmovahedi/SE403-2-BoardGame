<template>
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
</template>

<script setup>
import PopularItem from '@/components/PopularItem.vue'
import { usePopularItems } from '~/composables/usePopularItems'

const { activeTab, filteredItems } = usePopularItems()
</script> 