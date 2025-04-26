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
      <el-form-item>
        <div class="flex justify-center w-full">
          <el-upload
            class="upload-demo !rounded-3xl"
            drag
            action="https://run.mocky.io/v3/9d059bf9-4660-45f2-925d-ce80ad6c4d15"
            multiple
          >
            <Icon
              class="text-[#A8ABB2]"
              size="70"
              name="garden:cloud-upload-26"
            />
            <div class="el-upload__text">
              فایل را به اینجا بکشید یا <em>برای آپلود کلیک کنید</em>
            </div>
            <template #tip>
              <div class="el-upload__tip flex justify-center">
                <div class="text-sm">
                  فایل‌های jpg/png با حجم کمتر از 500 کیلوبایت.
                </div>
              </div>
            </template>
          </el-upload>
        </div>
      </el-form-item>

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
    <div class="flex-[1.8] bg-white p-6 rounded-[2.5rem] shadow-md mr-14">
      <h3 class="text-lg font-bold mb-4">جزئیات بیشتر</h3>

      <div class="flex gap-9">
        <!-- تعداد بازیکنان -->
        <el-form-item label="حداقل بازیکن">
          <template #label>
            <div class="flex gap-2 items-center">
              <Icon
                class="text-[#A8ABB2]"
                size="20"
                name="ic:baseline-people-alt"
              ></Icon>
              <div>حداقل بازیکن</div>
            </div>
          </template>
          <el-input-number
            v-model="form.min_players"
            :min="1"
            :max="form.max_players || undefined"
            class="w-full"
          />
        </el-form-item>

        <div class="flex items-center">تا</div>

        <el-form-item label="حداکثر بازیکن">
          <el-input-number
            v-model="form.max_players"
            :min="form.min_players || 1"
            class="w-full"
          />
        </el-form-item>
      </div>

      <!-- تاریخ انتشار -->

      <el-form-item>
        <template #label>
          <div class="flex gap-2 items-center">
            <Icon
              class="text-[#A8ABB2]"
              size="20"
              name="solar:calendar-bold"
            ></Icon>
            <div>سال انتشار</div>
          </div>
        </template>
        <el-date-picker
          v-model="form.year_published"
          type="year"
          prefix-icon="false"
          class="!w-96"
        />
      </el-form-item>
      <!-- تعداد نسخه‌های موجود -->
      <el-form-item>
        <template #label>
          <div class="flex gap-2 items-center">
            <Icon
              class="text-[#A8ABB2]"
              size="20"
              name="solar:calendar-bold"
            ></Icon>
            <div>تعداد نسخه های موجود</div>
          </div>
        </template>
        <el-input-number v-model="form.owend_users" :min="1" class="!w-96" />
      </el-form-item>

      <div class="flex gap-7 ">
        <!-- امتیاز بازی -->
        <el-form-item label="امتیاز" class="!w-full ">
          <template #label>
            <div class="flex gap-2 items-center">
              <Icon
                class="text-[#A8ABB2]"
                size="20"
                name="material-symbols-light:kid-star"
              ></Icon>
              <div>امتیاز</div>
            </div>
          </template>
          <el-input-number
            v-model="form.rating_average"
            :min="0"
            :max="10"
            :step="0.1"
            class="!w-full flex-1"
          ></el-input-number>
        </el-form-item>

        <!-- ژانر بازی -->
        <el-form-item label="ژانر">
          <template #label>
            <div class="flex gap-2 items-center">
              <Icon
                class="text-[#A8ABB2]"
                size="20"
                name="material-symbols:swords-rounded"
              ></Icon>
              <div>ژانر</div>
            </div>
          </template>
          <el-select
            v-model="form.domins"
            multiple
            placeholder="ژانر بازی را انتخاب کنید"
            class="custom-input !w-96 flex-[1.9]"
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
      </div>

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
