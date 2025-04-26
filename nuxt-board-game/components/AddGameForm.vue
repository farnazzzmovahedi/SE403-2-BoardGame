<template>
  <el-form
    :model="form"
    label-width="120px"
    class="flex gap-24"
    :label-position="'top'"
  >
    <!-- راست -->
    <div class="flex-1 bg-white p-6 rounded-[2.5rem] shadow-md">
      <h3 class="text-lg font-bold mb-4">مشخصات اصلی</h3>

      <!-- نام بازی (با اتوکامپلیت) -->
      <el-form-item label="نام بازی">
        <el-autocomplete
          v-model="form.name"
          :fetch-suggestions="searchGames"
          placeholder="نام بازی را وارد کنید"
          @select="onGameSelect"
          class="custom-input"
        />
      </el-form-item>

      <!-- مدت زمان بازی -->
      <el-form-item label="مدت زمان (دقیقه)">
        <el-input-number
          v-model="form.play_time_minutes"
          class="!w-full !rounded-lg"
          controls-position="right"
          :min="1"
          :step="15"
        >
          <template #prefix>
            <Icon size="25" name="material-symbols:alarm"></Icon>
          </template>
        </el-input-number>
      </el-form-item>

      <!-- سطح دشواری -->
      <el-form-item label="سطح دشواری">
        <el-select
          v-model="form.complexity_average"
          class="!w-full"
          controls-position="right"
        >
          <el-option label="آسان" value="easy" />
          <el-option label="متوسط" value="medium" />
          <el-option label="سخت" value="hard" />
          <template #prefix>
            <Icon
              v-if="form.complexity_average == 'easy'"
              size="25"
              name="ri:emotion-laugh-fill"
            ></Icon>
            <Icon
              v-if="form.complexity_average == 'medium'"
              size="25"
              name="mdi:emoticon-neutral"
            ></Icon>
            <Icon
              v-if="form.complexity_average == 'hard'"
              size="24"
              name="ion:sad"
            ></Icon>
          </template>
        </el-select>
      </el-form-item>
    </div>

    <!-- چپ -->
    <div class="flex-[1.8] bg-white p-6 rounded-[2.5rem] shadow-md">
      <h3 class="text-lg font-bold mb-4">جزئیات بیشتر</h3>

      <!-- تعداد بازیکنان -->
      <el-form-item label="حداقل بازیکن">
        <el-input-number
          v-model="form.min_players"
          :min="1"
          class="w-full"
          controls-position="right"
        />
      </el-form-item>

      <el-form-item label="حداکثر بازیکن">
        <el-input-number
          v-model="form.max_players"
          :min="1"
          class="w-full"
          controls-position="right"
        />
      </el-form-item>

      <!-- تاریخ انتشار -->
      <el-form-item label="سال انتشار">
        <el-input-number
          v-model="form.year_published"
          :min="1900"
          class="w-full"
          controls-position="right"
        />
      </el-form-item>

      <!-- تعداد نسخه‌های موجود -->
      <el-form-item label="تعداد نسخه‌ها">
        <el-input-number
          v-model="form.owend_users"
          :min="0"
          class="w-full"
          controls-position="right"
        />
      </el-form-item>

      <!-- امتیاز بازی -->
      <el-form-item label="امتیاز">
        <el-input-number
          v-model="form.rating_average"
          :min="0"
          :max="10"
          :step="0.1"
          class="w-full"
          controls-position="right"
        />
      </el-form-item>

      <!-- ژانر بازی -->
      <el-form-item label="ژانر">
        <el-select
          v-model="form.domins"
          multiple
          placeholder="ژانر بازی را انتخاب کنید"
          class="custom-input"
          :style="{ '--el-border-radius-base': '0.7rem' }"
        >
          <el-option
            v-for="genre in genres"
            :key="genre"
            :label="genre"
            :value="genre"
          />
        </el-select>
      </el-form-item>

      <!-- توضیحات -->
      <el-form-item label="توضیحات">
        <el-input
          v-model="form.description"
          type="textarea"
          rows="4"
          placeholder="توضیحات بازی را وارد کنید"
        />
      </el-form-item>
    </div>
  </el-form>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useFetch } from "#app";
import type { Boardgame } from "~/types/api";
import { useRuntimeConfig } from "#imports";
import { useAuth } from "~/composables/useAuth"; // اگر import نداشتی، اضافه کن

const { accessToken } = useAuth();

// API Base
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

// داده‌های فرم
const form = ref<Partial<Boardgame>>({
  name: "",
  min_players: 1,
  max_players: 4,
  play_time_minutes: 0,
  complexity_average: "easy",
  owend_users: 0,
  rating_average: 0,
  domins: [],
  description: "",
});

// پیشنهاد‌های اتوکامپلیت
const suggestions = ref<Boardgame[]>([]);

// ژانرهای پیش‌فرض (برای el-select ژانرها)
const genres = ["استراتژیک", "مهمانی", "کارت", "فکری", "خانوادگی", "کودک"];

// تابع جستجوی اتوکامپلیت
const searchGames = async (queryString: string) => {
  if (!queryString) return [];

  const token = accessToken.value || localStorage.getItem("accessToken");

  const { data } = await useFetch<Boardgame[]>(
    `${apiBase}cafes/games/search/`,
    {
      method: "POST",
      body: { search: queryString },
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  return data.value ?? [];
};

// وقتی کاربر یک بازی رو انتخاب می‌کنه
const onGameSelect = (item: Record<string, any>) => {
  const game = item as Boardgame;

  form.value.name = game.name;
  form.value.min_players = game.min_players;
  form.value.max_players = game.max_players;
  form.value.play_time_minutes = game.play_time_minutes;
  form.value.year_published = game.year_published;
  form.value.min_age = game.min_age;
  form.value.description = game.description;
  form.value.rating_average = game.rating_average;
  form.value.complexity_average = game.complexity_average;
  form.value.owend_users = game.owend_users;
  form.value.domins = game.domins;
};
</script>

<style></style>
