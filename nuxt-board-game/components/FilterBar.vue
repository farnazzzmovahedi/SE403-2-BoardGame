<template>
  <div
    class="sidebar bg-white px-8 relative z-10 overflow-y-visible overflow-x-visible rounded-3xl"
  >
    <el-form label-position="top">
      <el-form-item label="سطح دشواری">
        <el-select v-model="filters.complexity" placeholder="انتخاب کنید">
          <el-option
            v-for="item in complexities"
            :key="item"
            :label="item"
            :value="item"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="ژانر">
        <el-select v-model="filters.genre" placeholder="انتخاب کنید">
          <el-option
            v-for="item in genres"
            :key="item"
            :label="item"
            :value="item"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="مدت زمان (حداکثر)">
        <el-slider v-model="filters.maxTime" :max="300" />
      </el-form-item>

      <el-form-item label="امتیاز (حداقل)">
        <el-slider v-model="filters.minRating" :max="10" :step="0.1" />
      </el-form-item>

      <el-form-item label="تعداد نفرات (حداکثر)">
        <el-slider v-model="filters.maxPlayers" :max="20" />
      </el-form-item>
    </el-form>
  </div>
</template>

<script lang="ts" setup>
import type { GameItemResponse } from "@/types/api";
import { ref, computed, onBeforeMount } from "vue";
import { useAuth } from "~/composables/useAuth";
const { accessToken, user, authInit } = useAuth();
const boardGames = ref<GameItemResponse[]>([]);
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

onBeforeMount(async () => {
  try {
    // ابتدا اطلاعات کاربر را بارگذاری می‌کنیم
    authInit();

    // اطمینان از اینکه توکن و اطلاعات کاربر موجود باشد
    const token = accessToken.value || localStorage.getItem("accessToken");
    if (!token || !user.value?.cafe?.cafe_id) {
      console.error("توکن یا کافه یافت نشد");
      return;
    }

    const cafeId = user.value?.cafe?.cafe_id;
    console.log(cafeId);

    // ارسال ریکوئست و تغییر وضعیت isLoading به false بعد از دریافت داده‌ها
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

// فیلترها
const filters = ref({
  complexity: "",
  genre: "",
  maxTime: 120,
  minRating: 0,
  maxPlayers: 10,
});

// لیست‌های انتخابی
const complexities = ["easy", "medium", "hard"];
const genres = [
  "Strategy Games",
  "Thematic Games",
  "Wargames",
  "Family Games",
  "Customizable Games",
  "Abstract Games",
  "Party Games",
  "Children's Games",
];

// لیست فیلترشده
const filteredGames = computed(() =>
  boardGames.value.filter((game) => {
    return (
      (!filters.value.complexity ||
        game.game_detail.complexity_average === filters.value.complexity) &&
      (!filters.value.genre ||
        game.game_detail.domins?.includes(filters.value.genre)) &&
      game.game_detail.play_time_minutes <= filters.value.maxTime &&
      game.game_detail.rating_average >= filters.value.minRating &&
      game.game_detail.max_players <= filters.value.maxPlayers
    );
  })
);

// حالا filteredGames رو می‌تونی به parent emit کنی یا به لیست نمایش بازی‌ها وصل کنی
</script>

<style>
.sidebar {
  max-width: 270px;
  height: 100vh;
  color: white;
}
</style>
