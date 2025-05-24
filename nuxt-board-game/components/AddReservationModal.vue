<template>
  <el-dialog
    v-model="showAddReservationModal"
    title="رزرو جدید"
    width="600px"
    @close="closeAddReservationModal"
  >
    <div class="flex gap-4 h-full">
      <div class="flex-1">
        <el-form label-position="top">
          <el-form-item label="نام رزروکننده">
            <el-input
              v-model="addReservationForm.customer_name"
              placeholder="مثلاً علی رضایی"
            />
          </el-form-item>

          <el-form-item label="شماره تماس">
            <el-input
              v-model="addReservationForm.customer_phone"
              placeholder="مثلاً 09121234567"
            />
          </el-form-item>

          <el-form-item label="تعداد نفرات">
            <el-select
              v-model="addReservationForm.number_of_people"
              placeholder="انتخاب کنید"
            >
              <el-option
                v-for="n in 30"
                :key="n"
                :label="n + ' نفر'"
                :value="n"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="تاریخ و ساعت شروع">
            <div class="grid grid-cols-2 gap-2 w-full">
              <el-date-picker
                v-model="addReservationForm.start_date"
                type="date"
                placeholder="تاریخ"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                class="!w-full"
              />
              <el-time-picker
                v-model="addReservationForm.start_clock"
                format="HH:mm"
                value-format="HH:mm"
                placeholder="ساعت"
                class="!w-full"
              />
            </div>
          </el-form-item>

          <el-form-item label="میز انتخابی">
            <el-select
              v-model="addReservationForm.table_number"
              placeholder="انتخاب میز"
            >
              <el-option
                v-for="table in tables"
                :key="table.table_id"
                :label="`میز ${table.table_number}`"
                :value="table.table_number"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="بازی">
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
        class="bg-gray-100 p-3 rounded-md flex-1 h-[425px] overflow-y-scroll"
      >
        <h4 class="font-bold mb-2">لیست میزها</h4>
        <div class="grid grid-cols-2 gap-2">
          <div
            v-for="table in tables"
            :key="table.table_id"
            class="p-2 rounded-md border"
            :class="{
              'bg-green-100 border-green-500': table.status === 'در دسترس',
              'bg-red-100 border-red-500': table.status === 'در حال استفاده',
              'bg-yellow-100 border-yellow-500': table.status === 'رزرو شده',
            }"
          >
            <p>میز: {{ table.table_number }}</p>
            <p>ظرفیت: {{ table.capacity }}</p>
            <p>وضعیت: {{ table.status }}</p>

            <!-- نمایش نزدیک‌ترین رزرو اگر میز رزرو شده باشد -->
            <!-- <p v-if="table.status === 'رزرو شده' && table.next_reservation">
              نزدیک‌ترین رزرو: {{ table.next_reservation.start_date }} -
              {{ table.next_reservation.start_clock }}
            </p> -->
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
});
</script>
