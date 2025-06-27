<template>
  <AddGameForm v-if="isAddGameModalOpen" />
  <div v-else class="py-14 px-10">
    <div v-if="isLoading" class="flex justify-center items-center">
      <Icon
        size="50"
        class="text-primary"
        name="material-symbols:hourglass-bottom"
      />
      <span class="text-grayText">در حال بارگذاری...</span>
    </div>

    <div class="flex flex-row-reverse gap-x-8" v-else>
      <div v-if="isFilterBarOpen" class="w-96">
        <FilterBar
          v-model:filters="activeFilters"
          :on-reset="resetFilters"
          @apply-filters="onApplyFilters"
        />
      </div>
      <div class="flex-1">
        <div
          :class="[
            'grid gap-y-28 gap-x-36 mb-8 mt-10',
            isFilterBarOpen ? 'grid-cols-3 ' : 'grid-cols-4 ',
          ]"
        >
          <ItemCard
            v-for="game in paginatedBoardGames"
            :key="game.cafe_game_id"
            :id="game.cafe_game_id"
            :image="game.game_detail.image_url"
            :title="game.game_detail.name"
            :players="`${game.game_detail.min_players}-${game.game_detail.max_players}`"
            :duration="Math.ceil(game.game_detail.play_time_minutes / 60)"
            :domains="game.game_detail.domains"
            
          />
        </div>
        <el-pagination
          v-if="filteredBoardGames.length !== 0"
          background
          layout="prev, pager, next"
          :page-size="pageSize"
          :total="filteredBoardGames.length"
          v-model:current-page="currentPage"
          class="absolute bottom-10 left-1/2 transform -translate-x-1/2 z-50"
          style="direction: ltr"
        />

        <div
          class="font-extrabold text-3xl top-0 flex flex-col justify-center items-center"
          v-else
        >
          <Icon
            size="100"
            class="text-primary"
            name="material-symbols:sad-tab"
          />
          <h1 class="text-grayText">موردی یافت نشد</h1>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, onBeforeMount } from "vue";
import { useAuth } from "~/composables/useAuth";
import type { GameItemResponse } from "~/types/api";
import { useRuntimeConfig } from "#app";
import { useSearchQuery } from "~/composables/useSearchQuery";
import { useFilterBar } from "~/composables/useFilterBar";
import { useAddGame } from "~/composables/useAddGame";
import Description from "~/layouts/description.vue";
const { isFilterBarOpen, closeFilterBar, toggleFilterBar, openFilterBar } =
  useFilterBar();
const { isAddGameModalOpen, closeAddGameModal } = useAddGame();
const { searchQuery } = useSearchQuery();
const activeFilters = ref({
  complexity: [],
  genre: [],
  minTime: 0,
  maxTime: 6000,
  minRating: 0,
  maxRating: 10,
  minPlayers: 1,
  maxPlayers: 999,
});
function resetFilters() {
  activeFilters.value = {
    complexity: [],
    genre: [],
    minTime: 0,
    maxTime: 6000,
    minRating: 0,
    maxRating: 10,
    minPlayers: 1,
    maxPlayers: 999,
  };
}
const onApplyFilters = (filters: typeof activeFilters.value) => {
  activeFilters.value = filters;
};

const filteredBoardGames = computed(() =>
  boardGames.value.filter((game) => {
    const detail = game.game_detail;

    const matchesSearch =
      !searchQuery.value ||
      detail?.name.toLowerCase().includes(searchQuery.value.toLowerCase());

    const matchesFilters =
      (!activeFilters.value.complexity.length ||
        activeFilters.value.complexity.includes(detail.complexity_average)) &&
      (!activeFilters.value.genre.length ||
        detail.domains?.some((domain) => activeFilters.value.genre.includes(domain))) &&
      detail.play_time_minutes >= activeFilters.value.minTime &&
      detail.play_time_minutes <= activeFilters.value.maxTime &&
      detail.rating_average >= activeFilters.value.minRating &&
      detail.rating_average <= activeFilters.value.maxRating &&
      detail.min_players >= activeFilters.value.minPlayers &&
      detail.max_players <= activeFilters.value.maxPlayers;

    return matchesSearch && matchesFilters;
  })
);

const paginatedBoardGames = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value;
  return filteredBoardGames.value.slice(start, start + pageSize.value);
});

const { accessToken, user, fetchUser, authInit } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

const boardGames = ref<GameItemResponse[]>([]);
const currentPage = ref(1);
const pageSize = computed(() => (isFilterBarOpen.value ? 6 : 8));

const isLoading = ref(true);

onUnmounted(() => {
  closeAddGameModal();
});

onBeforeMount(async () => {
  try {
    await authInit();

    const token = accessToken.value || localStorage.getItem("accessToken");
    if (!token) {
      console.error("توکن دسترسی یافت نشد. لطفاً دوباره وارد شوید.");
      return;
    }

    if (!user.value?.cafe?.cafe_id) {
      console.error("مشخصات کافه یافت نشد. لطفاً صفحه را رفرش کنید.");
      return;
    }

    const cafeId = user.value.cafe.cafe_id;

    const { data, error } = await useFetch<GameItemResponse[]>(
      `${apiBase}games/`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (error.value) {
      console.error("مشکلی در دریافت لیست بازی‌ها پیش آمده است");
      console.error("خطا در گرفتن لیست بازی‌ها:", error.value);
      return;
    }

    boardGames.value = data.value ?? [];
  } catch (err) {
    console.error("خطای ناگهانی در بارگذاری بازی‌ها");
    console.error("خطای ناگهانی:", err);
  } finally {
    isLoading.value = false;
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
