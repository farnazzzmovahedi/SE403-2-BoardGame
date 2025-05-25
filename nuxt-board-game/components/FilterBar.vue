<template>
  <div
    class="pt-10 h-[calc(100vh-300px)] flex flex-col items-center bg-white px-10 relative z-10 overflow-hidden rounded-3xl"
  >
    <el-form class="w-full overflow-y-auto overflow-x-hidden" label-position="top">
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
        <div class="flex gap-5 mt-5">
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
          <div class="flex items-center"></div>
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
        <el-divider></el-divider>
      </el-form-item>
      <el-form-item>
        <div class="flex gap-5">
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
          <div class="flex items-center"></div>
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
        <el-divider></el-divider>
      </el-form-item>
      <el-form-item>
        <div class="flex gap-5">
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
          <div class="flex items-center"></div>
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
      <div class="flex justify-center items-center px-5 mt-10 mb-10">
        <el-button class="flex-1" type="primary" @click="applyFilters"
          >اعمال</el-button
        >
        <el-button @click="() => onReset?.()" class="flex-1" plain type="danger"
          >ریست کردن</el-button
        >
      </div>
    </el-form>
  </div>
</template>

<script lang="ts" setup>
import { ref } from "vue";
const emit = defineEmits(["apply-filters"]);
const props = defineProps<{
  onReset?: () => void;
}>();
const applyFilters = () => {
  emit("apply-filters", filters.value);
};

// فیلترها
const filters = ref({
  complexity: [],
    genre: [],
    minTime: 0,
    maxTime: 120,
    minRating: 0,
    maxRating: 10,
    minPlayers: 1,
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



// حالا filteredGames رو می‌تونی به parent emit کنی یا به لیست نمایش بازی‌ها وصل کنی
</script>

<style>
.sidebar {
  max-width: 400px;
  height: 100vh;
  color: white;
}
</style>
