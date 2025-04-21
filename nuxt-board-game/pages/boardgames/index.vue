<template>
  <div class="py-20 px-10">
    <div
      class="grid gap-y-28 gap-x-36 grid-cols-4 grid-rows-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 mb-8"
    >
      <ItemCard
        v-for="game in paginatedBoardGames"
        :key="game.id"
        :image="game.image"
        :title="game.title"
        :players="game.players"
        :duration="game.duration"
      />
    </div>

    <el-pagination
      background
      layout="prev, pager, next"
      :page-size="pageSize"
      :total="boardGames.length"
      v-model:current-page="currentPage"
      class="flex justify-center bottom-0 relative items-center"
      style="direction: ltr"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";

const boardGames = Array.from({ length: 40 }, (_, i) => ({
  id: i + 1,
  image: "@/assets/images/logo.png", // یا URL واقعی
  title: `بردگیم شماره ${i + 1}`,
  players: `${2 + (i % 4)}`, // بین 2 تا 5 نفر
  duration: `${1 + (i % 3)}`, // بین 1 تا 3 ساعت
}));

const currentPage = ref(1);
const pageSize = 8;

const paginatedBoardGames = computed(() => {
  const start = (currentPage.value - 1) * pageSize;
  return boardGames.slice(start, start + pageSize);
});
</script>

<style scoped>
.el-pagination {
  --el-pagination-border-radius: 1rem;
}
</style>
