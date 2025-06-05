<template>
<NuxtLink
    :to="`/boardGames/game/${item.id}`"
    class="flex items-center gap-4 p-1 rounded-[20px] hover:bg-gray-100 transition-all duration-250"
  >
  <div class="flex items-center gap-4 p-1 rounded-[20px]">
    <div class="text-gray-500 rounded-[20px] flex pl-4 transition-all duration-250 hover:bg-gray-100 w-full">
      <div class="flex w-[60px] h-[60px] rounded-[17px] bg-[#6DB7B275] items-center justify-center">
        <img :src=wingspanImg class="w-[40px] h-[50px] rounded-xl" />
      </div>
      <div class="flex flex-col text-left pl-4 gap-2">
        <span class="font-bold text-small text-left">{{ item.name }}</span>
        <span class="text-xs text-gray-400">{{ item.plays }} بار بازی شده</span>
      </div>
    </div>
  </div>
  </NuxtLink>
</template>
<script setup>
import wingspanImg from '@/assets/images/wingspan.png'

defineProps({
  item: {
    type: Object,
    required: true,
  }
})
</script>