<template>
  <div
    class="pt-10 h-auto flex flex-col items-center bg-white px-10 relative z-10 overflow-y-visible overflow-x-visible rounded-3xl"
  >
    <el-form class="h-screen" label-position="top">
      <el-form-item label="سطح دشواری">
        <el-select
          multiple
          collapse-tags
          collapse-tags-tooltip
          v-model="filters.complexity"
          placeholder="انتخاب کنید"
        >
          <el-option
            v-for="item in complexities"
            :key="item"
            :label="item"
            :value="item"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="ژانر">
        <el-select
          multiple
          collapse-tags
          collapse-tags-tooltip
          v-model="filters.genre"
          placeholder="انتخاب کنید"
        >
          <el-option
            v-for="item in genres"
            :key="item"
            :label="item"
            :value="item"
          />
        </el-select>
      </el-form-item>
      <el-form-item>
        <div class="flex gap-2">
          <!-- تعداد بازیکنان -->

          <el-form-item class="w-32">
            <template #label>
              <div class="flex gap-2 items-center">
                <Icon
                  class="text-[#A8ABB2]"
                  size="25"
                  name="material-symbols-light:timer-arrow-up-rounded"
                ></Icon>
                <div>حداکثر زمان</div>
              </div>
            </template>
            <el-input-number
              controls-position="right"
              v-model="filters.maxTime"
              :min="filters.minTime || 1"
              :max="6000"
              :step="15"
              class="w-full"
            />
          </el-form-item>
          <div class="flex items-center">تا</div>
          <el-form-item class="w-32">
            <template #label>
              <div class="flex gap-2 items-center">
                <Icon
                  class="text-[#A8ABB2]"
                  size="25"
                  name="material-symbols-light:timer-arrow-down-rounded"
                ></Icon>
                <div>حداقل زمان</div>
              </div>
            </template>
            <el-input-number
              controls-position="right"
              v-model="filters.minTime"
              :min="0"
              :max="filters.maxTime || 120"
              :step="15"
            />
          </el-form-item>
        </div>
      </el-form-item>
      <el-form-item>
        <div class="flex gap-2">
          <!-- تعداد بازیکنان -->

          <el-form-item class="w-32">
            <template #label>
              <div class="flex gap-2 items-center">
                <Icon
                  class="text-[#A8ABB2]"
                  size="25"
                  name="line-md:star-filled"
                ></Icon>
                <div>حداکثر امتیاز</div>
              </div>
            </template>
            <el-input-number
              controls-position="right"
              v-model="filters.maxRating"
              :min="filters.minRating || 0"
              :max="10"
              :step="1"
              class="w-full"
            />
          </el-form-item>
          <div class="flex items-center">تا</div>
          <el-form-item class="w-32">
            <template #label>
              <div class="flex gap-2 items-center">
                <Icon
                  class="text-[#A8ABB2]"
                  size="25"
                  name="line-md:star-alt"
                ></Icon>
                <div>حداقل امتیاز</div>
              </div>
            </template>
            <el-input-number
              controls-position="right"
              v-model="filters.minRating"
              :min="0"
              :max="filters.maxRating || 10"
              :step="1"
              class="w-full"
            />
          </el-form-item>
        </div>
      </el-form-item>
      <el-form-item>
        <div class="flex gap-2">
          <!-- تعداد بازیکنان -->

          <el-form-item class="w-32">
            <template #label>
              <div class="flex gap-2 items-center">
                <Icon
                  class="text-[#A8ABB2]"
                  size="25"
                  name="ic:round-people-alt"
                ></Icon>
                <div>حداکثر نفرات</div>
              </div>
            </template>
            <el-input-number
              controls-position="right"
              v-model="filters.maxPlayers"
              :min="filters.minPlayers || 1"
              :max="999"
              :step="1"
              class="w-full"
            />
          </el-form-item>
          <div class="flex items-center">تا</div>
          <el-form-item class="w-32">
            <template #label>
              <div class="flex gap-2 items-center">
                <Icon
                  class="text-[#A8ABB2]"
                  size="22"
                  name="icon-park-solid:people"
                ></Icon>
                <div>حداقل نفرات</div>
              </div>
            </template>
            <el-input-number
              controls-position="right"
              v-model="filters.minPlayers"
              :min="1"
              :max="filters.maxPlayers || 999"
              :step="1"
              class="w-full"
            />
          </el-form-item>
        </div>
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
  minTime: 0,
  maxTime: 60,
  minRating: 0,
  maxRating: 10,
  minPlayers: 2,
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
    const detail = game.game_detail;

    return (
      (!filters.value.complexity ||
        detail.complexity_average === filters.value.complexity) &&
      (!filters.value.genre || detail.domins?.includes(filters.value.genre)) &&
      // Play Time between minTime and maxTime
      detail.play_time_minutes >= filters.value.minTime &&
      detail.play_time_minutes <= filters.value.maxTime &&
      // Rating between minRating and maxRating
      detail.rating_average >= filters.value.minRating &&
      detail.rating_average <= filters.value.maxRating &&
      // Players between minPlayers and maxPlayers
      detail.min_players >= filters.value.minPlayers &&
      detail.max_players <= filters.value.maxPlayers
    );
  })
);

// حالا filteredGames رو می‌تونی به parent emit کنی یا به لیست نمایش بازی‌ها وصل کنی
</script>

<style>
.sidebar {
  max-width: 350px;
  height: 100vh;
  color: white;
}
</style>
