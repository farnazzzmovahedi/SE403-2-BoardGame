<template>
  <el-dialog
    v-model="showAddSessionModal"
    title="سشن جدید"
    width="600px"
    @close="closeAddSessionModal"
  >
    <div class="flex gap-4 h-full">
      <div class="flex-1">
        <el-form label-position="top">
          <el-form-item label="رزرو">
            <el-select
              v-model="selectedReservation"
              placeholder="انتخاب رزرو"
              clearable
              @change="handleReservationSelect"
            >
              <el-option
                v-for="reservation in reservations"
                :key="reservation.reservation_id"
                :label="`${reservation.customer_name} - ${reservation.start_date} ${reservation.start_time}`"
                :value="reservation"
              />
            </el-select>
          </el-form-item>

          <el-form-item label="تعداد نفرات">
            <el-select
              v-model="addSessionForm.customer_count"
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

          <el-form-item label="بازی‌ها">
            <el-select
              v-model="selectedGames"
              multiple
              placeholder="انتخاب بازی‌ها"
            >
              <el-option
                v-for="game in gameList"
                :key="game.cafe_game_id"
                :label="game.game_detail.name"
                :value="game.cafe_game_id"
              />
            </el-select>
          </el-form-item>

          <el-form-item label="تاریخ و ساعت شروع">
            <div class="grid grid-cols-2 gap-2 w-full">
              <el-date-picker
                v-model="addSessionForm.start_date"
                type="date"
                placeholder="تاریخ"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                class="!w-full"
              />
              <el-time-picker
                v-model="addSessionForm.start_time"
                format="HH:mm:ss"
                value-format="HH:mm:ss"
                placeholder="ساعت"
                class="!w-full"
              />
            </div>
          </el-form-item>

          <el-form-item label="میز انتخابی">
            <el-select
              v-model="addSessionForm.table_id"
              placeholder="انتخاب میز"
            >
              <el-option
                v-for="table in tables"
                :key="table.table_id"
                :label="`میز ${table.table_number}`"
                :value="table.table_id"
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
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <el-button @click="closeAddSessionModal">لغو</el-button>
      <el-button type="primary" :loading="loading" @click="handleSubmit">
        ثبت سشن
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { onMounted, ref, computed } from "vue";
import { useSession } from "~/composables/useSession";
import { useAuth } from "~/composables/useAuth";
import { useFetch } from "#app";
import { ElMessage } from "element-plus";
import type { TableInfo, GameItemResponse, CreateSessionRequest, ReservationListItem } from "~/types/api";

const {
  addSessionForm,
  showAddSessionModal,
  closeAddSessionModal,
  submitSession,
  setTables,
  setGames,
  loading,
} = useSession();

const tables = ref<TableInfo[]>([]);
const gameList = ref<GameItemResponse[]>([]);
const selectedGames = ref<number[]>([]);
const reservations = ref<ReservationListItem[]>([]);
const selectedReservation = ref<ReservationListItem | null>(null);

const { accessToken } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

const fetchReservations = async () => {
  const token = accessToken.value || localStorage.getItem("accessToken");

  const { data, error } = await useFetch<ReservationListItem[]>(`${apiBase}reservations/`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (error.value) {
    ElMessage.error("خطا در دریافت لیست رزروها");
    return;
  }

  reservations.value = data.value ?? [];
};

const handleReservationSelect = (reservation: ReservationListItem | null) => {
  if (reservation) {
    const selectedTable = tables.value.find(t => t.table_number === reservation.table_number);
    if (selectedTable) {
      addSessionForm.value.table_id = selectedTable.table_id;
      addSessionForm.value.start_date = reservation.start_date;
      addSessionForm.value.start_time = reservation.start_time;
      addSessionForm.value.customer_count = reservation.number_of_people;
    }
  } else {
    // Reset form when reservation is cleared
    addSessionForm.value.table_id = 0;
    addSessionForm.value.start_date = "";
    addSessionForm.value.start_time = "";
    addSessionForm.value.customer_count = 0;
  }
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
  setTables(tables.value);
};

const fetchGames = async () => {
  const token = accessToken.value || localStorage.getItem("accessToken");

  const { data, error } = await useFetch<GameItemResponse[]>(`${apiBase}games/`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (error.value) {
    ElMessage.error("خطا در دریافت لیست بازی‌ها");
    return;
  }

  gameList.value = data.value ?? [];
  setGames(gameList.value);
};

const handleSubmit = async () => {
  if (!addSessionForm.value.table_id || !addSessionForm.value.start_date || !addSessionForm.value.start_time || !selectedGames.value.length) {
    ElMessage.warning("لطفاً تمام فیلدهای ضروری را پر کنید");
    return;
  }

  const sessionData: CreateSessionRequest = {
    table_id: addSessionForm.value.table_id,
    start_date: addSessionForm.value.start_date,
    start_time: addSessionForm.value.start_time,
    customer_count: addSessionForm.value.customer_count,
    games: selectedGames.value,
    reservation_id: selectedReservation.value?.reservation_id
  };

  await submitSession(sessionData);
};

onMounted(async () => {
  await Promise.all([fetchTables(), fetchGames(), fetchReservations()]);
});
</script> 