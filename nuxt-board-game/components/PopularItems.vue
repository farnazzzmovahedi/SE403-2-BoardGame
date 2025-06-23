<template>
  <el-card
    class="h-full"
    shadow="never"
    :body-style="{
      padding: '1rem',
      display: 'flex',
      flexDirection: 'column',
      height: '100%',
      borderRadius: '40px',
    }"
    style="box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04); border-radius: 40px;"
  >
    <!-- Header -->
    <div class="flex items-center gap-2 text-gray-600 m-3">
      <Icon name="fa6-solid:ranking-star" class="w-[30px] h-[24px]" />
      <h1 class="text-xl font-semibold">محبوب‌ترین‌ها</h1>
    </div>

    <!-- Popular Items List -->
    <el-scrollbar height="500" class="space-y-3">
      <template v-if="popularItems.length">
        <NuxtLink
          v-for="item in popularItems"
          :key="item.cafe_game_id"
          :to="`/boardgames/game/${item.cafe_game_id}`"
          class="flex items-center gap-3 bg-white rounded-xl p-3 shadow-sm hover:bg-gray-50 transition"
        >
          <!-- Game Image -->
          <div class="bg-[#6DB7B275] w-[60px] h-[60px] rounded-2xl p-1 flex justify-center items-center shrink-0">
            <img
              :src="item.image_url || defaultImg"
              alt="Game"
              class="object-contain w-full h-full rounded-xl"
            />
          </div>

          <!-- Info -->
          <div class="flex flex-col">
            <h3 class="text-sm font-bold text-gray-500 line-clamp-2">
              {{ item.game_name }}
            </h3>
            <p class="text-xs text-gray-400">
              {{ toPersianDigits(item.usage_count) }} بار بازی شده
            </p>
          </div>
        </NuxtLink>
      </template>

      <!-- No Items -->
      <template v-else>
        <div
          class="flex flex-col justify-center items-center"
          style="min-height: 500px"
        >
          <Icon size="50" class="text-primary" name="material-symbols:sad-tab" />
          <h1 class="text-grayText font-extrabold text-xl mt-4">
            موردی یافت نشد
          </h1>
        </div>
      </template>
    </el-scrollbar>
  </el-card>
</template>

<script setup>
import { usePopularItems } from '~/composables/usePopularItems'
import defaultImg from '@/assets/images/default_img.png'

const { popularItems } = usePopularItems()
</script>
