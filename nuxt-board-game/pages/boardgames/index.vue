<template>
  <AddGameForm v-if="isAddGameModalOpen" />
  <div v-else class="py-20 px-10">
    <div
      class="grid gap-y-28 gap-x-36 grid-cols-4 grid-rows-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 mb-8"
    >
      <ItemCard
        v-for="game in paginatedBoardGames"
        :key="game.game_id"
        :image="'/images/boardgame-placeholder.png'"
        :title="game.game_detail.name"
        :players="`${game.game_detail.min_players}-${game.game_detail.max_players}`"
        :duration="Math.ceil(game.game_detail.play_time_minutes / 60)"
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
    <div
      class="font-extrabold text-3xl top-0 flex flex-col justify-center items-center"
      v-else
    >
      <Icon size="100" class="text-primary" name="material-symbols:sad-tab">
      </Icon>
      <h1 class="text-grayText">موردی یافت نشد</h1>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, getCurrentInstance } from "vue";
import { useAuth } from "~/composables/useAuth";
import type { GameItemResponse } from "~/types/api";
import { useRuntimeConfig } from "#app";

import { useSearchQuery } from "~/composables/useSearchQuery";
const { isAddGameModalOpen, closeAddGameModal } = useAddGame();
const { searchQuery } = useSearchQuery();

const filteredBoardGames = computed(() => {
  if (!searchQuery.value) return boardGames.value;
  return boardGames.value.filter((game) =>
    game.game_detail?.name
      .toLowerCase()
      .includes(searchQuery.value.toLowerCase())
  );
});

const paginatedBoardGames = computed(() => {
  const start = (currentPage.value - 1) * pageSize;
  return filteredBoardGames.value.slice(start, start + pageSize);
});

const { accessToken, user } = useAuth();

const config = useRuntimeConfig();
const apiBase = config.public.apiBase;
const cafeId = user.value?.cafe?.cafe_id; // یا از route params بگیر

const boardGames = ref<GameItemResponse[]>([]);
const currentPage = ref(1);
const pageSize = 8;

onUnmounted(() => {
  closeAddGameModal();
});

onMounted(async () => {
  try {
    const token = accessToken.value || localStorage.getItem("accessToken");

    const { data, error } = await useFetch<GameItemResponse[]>(
      `${apiBase}cafes/${cafeId}/games/`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (error.value) {
      console.error("خطا در گرفتن لیست بازی‌ها:", error.value);
      return;
    }

    boardGames.value = data.value ?? [];
  } catch (err) {
    console.error("خطای ناگهانی:", err);
  }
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
