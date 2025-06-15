<template>
  <el-card
    class="flex flex-col h-full p-4"
    style="border-radius: 40px; box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04)"
  >
    <!-- Title -->
    <div class="flex items-center gap-2 text-gray-600">
      <Icon name="fa6-solid:ranking-star" class="w-6 h-6" />
      <h1 class="text-xl font-semibold">محبوب‌ترین‌ها</h1>
    </div>

    <!-- List -->
    <div class="mt-6 flex flex-col gap-3 max-h-[500px] overflow-auto">
      <template v-if="popularItems.length">
        <div
          v-for="item in popularItems"
          :key="item.cafe_game_id"
          class="flex items-center gap-3 bg-white rounded-xl p-3 shadow-sm"
        >
          <!-- Image with fallback -->
          <img
            :src="item.image ? item.image : defaultImg"
            alt="Game"
            class="w-14 h-14 rounded-2xl object-contain"
          />

          <!-- Info -->
          <div class="flex flex-col">
            <h3 class="text-sm font-bold text-gray-800">
              {{ item.game_name }}
            </h3>
            <p class="text-xs text-gray-500">
              {{ item.usage_count }} بار بازی شده
            </p>
          </div>
        </div>
      </template>

      <!-- No Items -->
      <div
        v-else
        class="flex flex-col justify-center items-center h-full"
        style="min-height: 500px"
      >
        <Icon size="50" class="text-primary" name="material-symbols:sad-tab" />
        <h1 class="text-grayText font-extrabold text-xl mt-4">
          موردی یافت نشد
        </h1>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { usePopularItems } from '~/composables/usePopularItems'
import defaultImg from '@/assets/images/default_img.png'

const { popularItems } = usePopularItems()
</script>
