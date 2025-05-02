<template>
  <div class="py-20 px-10">
    <div
      class="grid gap-y-28 gap-x-36 grid-cols-4 grid-rows-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 mb-8"
    >
      <ItemCard
        v-for="game in paginatedBoardGames"
        :key="game.game_id"
        :id="game.game_id"
        :image="'/images/boardgame-placeholder.png'"
        :title="game.name"
        :players="`${game.min_players}-${game.max_players}`"
        :duration="Math.ceil(game.play_time_minutes / 60)"
      />
    </div>

    <el-pagination
      v-if="filteredBoardGames.length !== 0"
      background
      layout="prev, pager, next"
      :page-size="pageSize"
      :total="filteredBoardGames.length"
      v-model:current-page="currentPage"
      class="flex justify-center bottom-0 relative items-center"
      style="direction: ltr"
    />
    <div class="font-extrabold text-3xl top-0 flex flex-col justify-center items-center" v-else>
      <Icon size="100" class="text-primary" name="material-symbols:sad-tab"> </Icon>
      <h1 class="text-grayText">موردی یافت نشد</h1>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue";
import ItemCard from "~/components/ItemCard.vue";
import type { Boardgame } from "~/types/api";
import { useSearchQuery } from "~/composables/useSearchQuery";

const { searchQuery } = useSearchQuery();

const boardGames = ref<Boardgame[]>([]);
const currentPage = ref(1);
const pageSize = 8;

const filteredBoardGames = computed(() => {
  if (!searchQuery.value) return boardGames.value;
  return boardGames.value.filter((game) =>
    game.name.toLowerCase().includes(searchQuery.value.toLowerCase())
  );
});

const paginatedBoardGames = computed(() => {
  const start = (currentPage.value - 1) * pageSize;
  return filteredBoardGames.value.slice(start, start + pageSize);
});

// ✅ Dummy data for testing
onMounted(() => {
  const dummyGames = [];
  for (let i = 1; i <= 12; i++) {
    dummyGames.push({
      game_id: i,
      name: `بازی شماره ${i}`,
      min_players: 2,
      max_players: 6,
      play_time_minutes: 60 + i * 5,
    });
  }
  boardGames.value = dummyGames;
  console.log("Dummy games loaded:", boardGames.value);
});

watch(searchQuery, () => {
  currentPage.value = 1;
});
</script>

<style scoped>
.el-pagination {
  --el-pagination-border-radius: 1rem;
}
</style>
