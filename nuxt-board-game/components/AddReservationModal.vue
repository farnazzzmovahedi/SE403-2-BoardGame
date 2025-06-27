<template>
  <el-dialog
    v-model="showAddReservationModal"
    title="رزرو جدید"
    width="700px"
    @close="closeAddReservationModal"
  >
    <div class="flex gap-4 h-full">
      <div class="flex-1">
        <el-form label-position="top">
          <el-form-item>
            <template #label>
              <div class="flex items-center gap-2">
                <Icon name="material-symbols:person" class="w-4 h-4" />
                <span>نام رزروکننده</span>
              </div>
            </template>
            <el-input v-model="addReservationForm.customer_name" />
          </el-form-item>

          <el-form-item>
            <template #label>
              <div class="flex items-center gap-2">
                <Icon name="mdi:phone" class="w-4 h-4" />
                <span>شماره تماس</span>
              </div>
            </template>
            <el-input v-model="addReservationForm.customer_phone" />
          </el-form-item>

          <el-form-item>
            <template #label>
              <div class="flex items-center gap-2">
                <Icon name="ic:twotone-people-alt" class="w-4 h-4" />
                <span>تعداد نفرات</span>
              </div>
            </template>
            <el-select
              v-model="addReservationForm.number_of_people"
              placeholder="انتخاب کنید"
            >
              <el-option
                v-for="n in 30"
                :key="n"
                :label="toPersianDigits(n) + ' نفر'"
                :value="n"
              />
            </el-select>
          </el-form-item>
          <el-form-item>
            <!-- آیکون‌های بالای ورودی‌ها -->
            <div class="flex gap-[115px] mb-2 mt-2 text-[#606266] w-full">
              <div class="flex items-center gap-1 text-sm ml-1">
                <Icon name="uil:calender" class="w-4 h-4" />
                <span>تاریخ</span>
              </div>
              <div class="flex items-center gap-1 text-sm">
                <Icon name="ic:round-access-time" class="w-4 h-4" />
                <span>ساعت</span>
              </div>
            </div>

            <div class="grid grid-cols-2 gap-2 w-full">
              <!-- DatePicker -->
              <DatePicker
                v-model="addReservationForm.start_date"
                mode="single"
                :column="1"
                placeholder="تاریخ را انتخاب کنید"
                class="!rounded-xl border border-gray-300 text-[#606266] !h-10 w-full pl-3"
                format="YYYY-MM-DD"

              >
                <template #icon></template>
              </DatePicker>

              <!-- TimePicker -->
              <el-time-picker
                v-model="addReservationForm.start_clock"
                format="HH:mm"
                value-format="HH:mm"
                placeholder="ساعت"
                class="!w-full !h-10 custom-time-picker"
                prefix-icon="null"
              />
            </div>
          </el-form-item>

          <el-form-item>
            <template #label>
              <div class="flex items-center gap-2">
                <Icon
                  name="material-symbols:table-restaurant-outline-rounded"
                  class="w-4 h-4"
                />
                <span>میز انتخابی</span>
              </div>
            </template>
            <el-select
              v-model="addReservationForm.table_number"
              placeholder="انتخاب میز"
            >
              <el-option
                v-for="table in tables"
                :key="table.table_id"
                :label="`میز ${toPersianDigits(table.table_number)}`"
                :value="table.table_number"
              />
            </el-select>
          </el-form-item>
          <el-form-item>
            <template #label>
              <div class="flex items-center gap-2">
                <Icon
                  name="material-symbols-light:toys-and-games"
                  class="w-4 h-4"
                />
                <span>بازی</span>
              </div>
            </template>
            <el-select
              v-model="addReservationForm.cafe_game_id"
              placeholder="انتخاب بازی"
            >
              <el-option
                v-for="game in gameList"
                :key="game.cafe_game_id"
                :label="game.game_detail.name"
                :value="game.cafe_game_id"
              />
            </el-select>
          </el-form-item>
        </el-form>
      </div>

      <div
        class="bg-gray-100 p-3 rounded-md flex-1 h-[520px] overflow-y-scroll"
      >
        <h4 class="font-bold mb-2 flex items-center gap-2">
          <Icon name="mdi:format-list-bulleted" class="w-4 h-4" />
          لیست میزها
        </h4>
        <div class="grid grid-cols-2 gap-2">
          <div
            v-for="table in tables"
            :key="table.table_id"
            class="p-2 rounded-md border text-sm"
            :class="{
              'bg-green-100 border-green-500': table.status === 'در دسترس',
              'bg-red-100 border-red-500': table.status === 'در حال استفاده',
              'bg-yellow-100 border-yellow-500': table.status === 'رزرو شده',
            }"
          >
            <!-- قسمت بالا: شماره و ظرفیت با خط جداکننده وسط -->
            <div class="flex justify-between items-center mb-2">
              <div class="flex-1 flex justify-center items-center gap-1">
                <span>میز {{ toPersianDigits(table.table_number) }}</span>
              </div>

              <!-- خط عمودی -->
              <div class="w-px h-5 bg-gray-300"></div>

              <div class="flex-1 flex justify-center items-center gap-1">
                <span>{{ toPersianDigits(table.capacity) }} نفر</span>
              </div>
            </div>

            <!-- خط افقی جداکننده -->
            <hr class="border-t border-gray-300 my-1" />

            <!-- وضعیت میز -->
            <div class="flex items-center gap-1 mt-2">
              <Icon
                name="iconamoon:information-circle-duotone"
                class="w-4 h-4"
              />
              <span>{{ table.status }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <el-button @click="closeAddReservationModal">لغو</el-button>
      <el-button type="primary" :loading="loading" @click="submitReservation">
        ثبت رزرو
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useReservation } from "~/composables/useReservation";
import { useAuth } from "~/composables/useAuth";
import { useFetch } from "#app";
import { ElMessage } from "element-plus";
import type { TableInfo, GameItemResponse } from "~/types/api";
import { toPersianDigits } from "~/composables/usePersianText";

const {
  addReservationForm,
  showAddReservationModal,
  closeAddReservationModal,
  submitReservation,
  setTables,
  loading,
} = useReservation();

const tables = ref<TableInfo[]>([]);
const gameList = ref<GameItemResponse[]>([]);

const { accessToken } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;
const setGames = (games: GameItemResponse[]) => {
  gameList.value = games;
};

const fetchGames = async () => {
  const token = accessToken.value || localStorage.getItem("accessToken");

  const { data, error } = await useFetch<GameItemResponse[]>(
    `${apiBase}games/`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  if (error.value) {
    ElMessage.error("خطا در دریافت لیست بازی‌ها");
    return;
  }

  gameList.value = data.value ?? [];
  setGames(gameList.value);
};

const fetchTables = async () => {
  const token = accessToken.value || localStorage.getItem("accessToken");

  const { data, error } = await useFetch<TableInfo[]>(`${apiBase}tables/`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (error.value) {
    ElMessage.error("خطا در دریافت لیست میزها");
    return;
  }

  tables.value = data.value ?? [];
};

onMounted(async () => {
  await Promise.all([fetchTables(), fetchGames()]);
  setTables(tables.value);
  console.log(addReservationForm.value.start_date);
});
</script>

<style scoped>
/* استایل‌های هماهنگ با مودال رزرو */
.pdp {
  --primary-color: rgba(0, 168, 150, 1);
  --secondary-color: rgb(134, 219, 211);
  --in-range-background: #c9f1fb;
  --radius: 0.25rem;
  --text-color: #495057;
  --hover-color: #000;
  --background: #fff;
  --border-color: #ced4da;
  --z-index: 1000;
  --disabled-opacity: 0.3;
  --icon-background: #e9ecef;
  --overlay-color: transparent;
  --main-box-shadow: 1px 1px 8px 1px rgba(116, 116, 116, 0.5);
  --day-dimensions: 2.08rem;
  --time-scale: 1;
}

.el-input__prefix {
  display: none;
}
</style>
