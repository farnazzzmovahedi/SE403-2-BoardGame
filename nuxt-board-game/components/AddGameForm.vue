<template>
  <el-form
    :model="form"
    label-width="120px"
    class="flex gap-24"
    :label-position="'top'"
  >
    <!-- راست -->
    <div class="flex-1 bg-white p-6 rounded-[2.5rem] shadow-md">
      <el-form-item>
        <div dir="rtl" class="flex justify-center w-full">
          <el-upload
            class="upload-demo !rounded-3xl"
            drag
            :auto-upload="false"
            :show-file-list="true"
            :limit="1"
            :file-list="fileList"
            :on-change="handleUploadChange"
            :on-remove="handleUploadRemove"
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
          v-model="state"
          :fetch-suggestions="querySearchAsync"
          placeholder="نام بازی را وارد کنید"
          @select="handleSelect"
          @change="handleInput"
          class="custom-input"
        />
      </el-form-item>

      <!-- مدت زمان بازی -->
      <el-form-item label="مدت زمان (دقیقه)">
        <el-select
          v-model="form.play_time_minutes"
          placeholder="مدت زمان را انتخاب یا وارد کنید"
          filterable
          allow-create
          :reserve-keyword="false"
          default-first-option
          :create-option="createOptionLabel"
          class="w-full"
          placement="bottom-start"
          :disabled="isReadonly"
        >
          <template #prefix>
            <Icon size="25" name="material-symbols:alarm"></Icon>
          </template>
          <el-option
            v-for="option in timeOptions"
            :key="option"
            :label="formatTime(option)"
            :value="option"
          />
        </el-select>
      </el-form-item>

      <!-- سطح دشواری -->
      <el-form-item label="سطح دشواری">
        <el-select
          :disabled="isReadonly"
          v-model="form.complexity_average"
          class="!w-full"
          controls-position="right"
        >
          <el-option label="آسان" value="آسان" />
          <el-option label="متوسط" value="متوسط" />
          <el-option label="سخت" value="سخت" />
          <template #prefix>
            <Icon
              v-if="form.complexity_average == 'آسان'"
              size="25"
              name="ri:emotion-laugh-fill"
            ></Icon>
            <Icon
              v-if="form.complexity_average == 'متوسط'"
              size="25"
              name="mdi:emoticon-neutral"
            ></Icon>
            <Icon
              v-if="form.complexity_average == 'سخت'"
              size="24"
              name="ion:sad"
            ></Icon>
          </template>
        </el-select>
      </el-form-item>
    </div>

    <!-- چپ -->
    <div class="flex-[1.8] bg-white p-6 rounded-[2.5rem] shadow-md mr-14">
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
            :disabled="isReadonly"
            v-model="form.min_players"
            :min="1"
            :max="form.max_players || undefined"
            class="w-full"
          />
        </el-form-item>

        <div class="flex items-center">تا</div>

        <el-form-item label="حداکثر بازیکن">
          <el-input-number
            :disabled="isReadonly"
            v-model="form.max_players"
            :min="form.min_players || 1"
            class="w-full"
          />
        </el-form-item>
      </div>

      <!-- تاریخ انتشار -->
      <div class="flex">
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
            :disabled="isReadonly"
          />
        </el-form-item>
      </div>
      <!-- تعداد نسخه‌های موجود -->
      <div class="flex">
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
          <el-input-number v-model="count" :min="1" class="!w-96" />
        </el-form-item>
      </div>

      <div class="flex gap-7">
        <!-- امتیاز بازی -->
        <el-form-item class="!w-full flex-1">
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
            :disabled="isReadonly"
            v-model="form.rating_average"
            :min="0"
            :max="10"
            :step="0.1"
            class="!w-full"
          ></el-input-number>
        </el-form-item>

        <!-- ژانر بازی -->
        <el-form-item class="!w-full flex-[3]">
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
            :disabled="isReadonly"
            v-model="form.domains"
            multiple
            collapse-tags
            collapse-tags-tooltip
            placeholder="ژانر بازی را انتخاب کنید"
            class="custom-input !w-full"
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
      <el-form-item>
        <template #label>
          <div class="flex gap-2 items-center">
            <Icon
              class="text-[#A8ABB2]"
              size="20"
              name="fluent:text-description-rtl-24-filled"
            ></Icon>
            <div>توضیحات بازی</div>
          </div>
        </template>
        <el-input
          :disabled="isReadonly"
          v-model="form.description"
          type="textarea"
          rows="10"
          placeholder="توضیحات بازی را وارد کنید"
        />
      </el-form-item>
    </div>
  </el-form>
</template>

<script setup lang="ts">
const state = ref("");

const {
  form,
  timeOptions,
  genres,
  count,
  isReadonly,
  createOptionLabel,
  formatTime,
  querySearchAsync,
  handleSelect,
  handleInput,
  fileList, // <-- Add this
  handleUploadChange,
  handleUploadRemove,
} = useAddGame();
</script>

<style>
.el-autocomplete-suggestion__list {
  max-width: 420px;
  direction: rtl !important;
}
.el-autocomplete-suggestion li {
  direction: rtl !important;
  max-width: 420px;
}
</style>
