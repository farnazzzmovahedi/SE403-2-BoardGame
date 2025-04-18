<template>
  <div class="p-10">
    <div class="grid grid-cols-4 grid-rows-2 gap-7 mb-8">
      <div
        v-for="game in paginatedBoardGames"
        :key="game.id"
        class="h-40 bg-gray-200 rounded-xl shadow-md flex items-center justify-center"
      >
        <span class="text-gray-600">بردگیم {{ game.id }}</span>
      </div>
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
}));

const currentPage = ref(1);
const pageSize = 8;

const paginatedBoardGames = computed(() => {
  const start = (currentPage.value - 1) * pageSize;
  return boardGames.slice(start, start + pageSize);
});
</script>

<style scoped>
.el-pagination{
    --el-pagination-border-radius: 1rem;
}

</style>
