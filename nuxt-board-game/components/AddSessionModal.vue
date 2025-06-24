<template>
  <el-dialog
    v-model="showAddSessionModal"
    title="سشن جدید"
    width="700px"
    @close="closeAddSessionModal"
  >
    <div class="flex gap-4 h-full">
      <div class="flex-1">
        <el-form label-position="top">
          <el-form-item>
            <template #label>
              <div class="flex items-center gap-2">
                <Icon name="material-symbols:lab-profile-outline" class="w-4 h-4" />
                <span>رزرو</span>
              </div>
            </template>
            <el-select
              v-model="selectedReservation"
              placeholder="انتخاب رزرو"
              clearable
              @change="handleReservationSelect"
              class="w-full"
            >
              <el-option
                v-for="reservation in reservations"
                :key="reservation.reservation_id"
                :label="`${reservation.customer_name} - میز ${toPersianDigits(reservation.table_number)} (${toPersianDigits(reservation.number_of_people)} نفر)`"
                :value="reservation.reservation_id"
                class="text-gray-900"
              />
            </el-select>
          </el-form-item>

          <el-form-item>
            <template #label>
              <div class="flex items-center gap-2">
                <Icon name="ic:twotone-people-alt" class="w-4 h-4" />
                <span>تعداد نفرات</span>
              </div>
            </template>
            <el-select
              v-model="addSessionForm.customer_count"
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
            <template #label>
              <div class="flex items-center gap-2">
                <Icon name="material-symbols-light:toys-and-games" class="w-4 h-4" />
                <span>بازی‌ها</span>
              </div>
            </template>
            <el-autocomplete
              v-model="searchQuery"
              :fetch-suggestions="querySearch"
              placeholder="جستجوی بازی..."
              class="w-full"
              @select="handleGameSelect"
              clearable
            >
              <template #default="{ item }">
                <div class="flex justify-between items-center w-full">
                  <span>{{ item.game_detail.name }}</span>
                  <span
                    class="text-sm"
                    :class="{
                      'text-green-700': item.count - item.in_use > 0,
                      'text-red-700': item.count - item.in_use === 0,
                    }"
                  >
                    موجودی: {{ toPersianDigits(item.count - item.in_use) }} از {{ toPersianDigits(item.count) }}
                  </span>
                </div>
              </template>
            </el-autocomplete>

            <!-- نمایش بازی‌های انتخاب شده -->
            <div class="mt-2 flex flex-wrap gap-2">
              <el-tag
                v-for="gameId in selectedGames"
                :key="gameId"
                closable
                @close="removeGame(gameId)"
                class="mb-1"
              >
                {{ getGameName(gameId) }}
              </el-tag>
            </div>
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
                v-model="addSessionForm.start_date"
                mode="single"
                :column="1"
                placeholder="تاریخ را انتخاب کنید"
                class="!rounded-xl border border-gray-300 text-[#606266] !h-10 w-full pl-3"
              >
                <template #icon> </template>
              </DatePicker>

              <!-- TimePicker -->
              <el-time-picker
                v-model="addSessionForm.start_time"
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
                <Icon name="material-symbols:table-restaurant-outline-rounded" class="w-4 h-4" />
                <span>میز انتخابی</span>
              </div>
            </template>
            <el-select
              v-model="addSessionForm.table_id"
              placeholder="انتخاب میز"
            >
              <el-option
                v-for="table in tables"
                :key="table.table_id"
                :label="`میز ${toPersianDigits(table.table_number)}`"
                :value="table.table_id"
              />
            </el-select>
          </el-form-item>
        </el-form>
      </div>

      <div
        class="bg-gray-100 p-3 rounded-md flex-1 h-[520px] overflow-y-scroll"
      >
        <!-- لیست میزها -->
        <div class="mb-6">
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
                <Icon name="iconamoon:information-circle-duotone" class="w-4 h-4" />
                <span>{{ table.status }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- لیست بازی‌ها -->
        <div>
          <h4 class="font-bold mb-2 flex items-center gap-2">
            <Icon name="mdi:format-list-bulleted" class="w-4 h-4" />
            لیست بازی‌ها
          </h4>
          <div class="grid grid-cols-2 gap-2">
            <div
              v-for="game in gameList"
              :key="game.cafe_game_id"
              class="p-2 rounded-md border text-sm"
              :class="{
                'bg-green-100 border-green-500': game.count - game.in_use > 0,
                'bg-red-100 border-red-500': game.count - game.in_use === 0,
              }"
            >
              <!-- قسمت بالا: نام بازی -->
              <div class="flex justify-between items-center mb-2">
                <div class="flex-1 flex justify-center items-center gap-1">
                  <span>{{ game.game_detail.name }}</span>
                </div>
              </div>

              <!-- خط افقی جداکننده -->
              <hr class="border-t border-gray-300 my-1" />

              <!-- موجودی بازی -->
              <div class="flex items-center gap-1 mt-2">
                <Icon name="iconamoon:information-circle-duotone" class="w-4 h-4" />
                <span
                  :class="{
                    'text-green-700': game.count - game.in_use > 0,
                    'text-red-700': game.count - game.in_use === 0,
                  }"
                >
                  موجودی: {{ toPersianDigits(game.count - game.in_use) }} از {{ toPersianDigits(game.count) }}
                </span>
              </div>
            </div>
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
import { onMounted, ref, computed, watch } from "vue";
import { useSession } from "~/composables/useSession";
import { useAuth } from "~/composables/useAuth";
import { useFetch } from "#app";
import { ElMessage } from "element-plus";
import { toPersianDigits } from "~/composables/usePersianText";
import type {
  TableInfo,
  GameItemResponse,
  CreateSessionRequest,
  ReservationListItem,
} from "~/types/api";

const {
  addSessionForm,
  showAddSessionModal,
  closeAddSessionModal,
  submitSession,
  setTables,
  setGames,
  loading,
} = useSession();

const test = ref("");

const tables = ref<TableInfo[]>([]);
const gameList = ref<GameItemResponse[]>([]);
const selectedGames = ref<number[]>([]);
const reservations = ref<ReservationListItem[]>([]);
const selectedReservation = ref<ReservationListItem | undefined>(undefined);

const { accessToken } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

const searchQuery = ref("");

const fetchReservations = async () => {
  const token = accessToken.value || localStorage.getItem("accessToken");

  const { data, error } = await useFetch<ReservationListItem[]>(
    `${apiBase}reservations/`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  if (error.value) {
    ElMessage.error("خطا در دریافت لیست رزروها");
    return;
  }

  reservations.value = data.value ?? [];
};

const handleReservationSelect = (reservationId: number | null) => {
  const reservation = reservationId
    ? reservations.value.find(r => r.reservation_id === reservationId)
    : null;

  if (reservation) {
    const selectedTable = tables.value.find(
      (t) => t.table_number === reservation.table_number
    );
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

// جستجو در لیست بازی‌ها
const querySearch = (
  queryString: string,
  cb: (data: GameItemResponse[]) => void
) => {
  const results = queryString
    ? gameList.value.filter((game) =>
        game.game_detail.name.toLowerCase().includes(queryString.toLowerCase())
      )
    : gameList.value;
  cb(results);
};

// انتخاب بازی
const handleGameSelect = (game: GameItemResponse) => {
  if (!selectedGames.value.includes(game.cafe_game_id)) {
    selectedGames.value.push(game.cafe_game_id);
  }
  searchQuery.value = "";
};

// حذف بازی از لیست انتخاب شده
const removeGame = (gameId: number) => {
  selectedGames.value = selectedGames.value.filter((id) => id !== gameId);
};

// دریافت نام بازی از روی ID
const getGameName = (gameId: number) => {
  const game = gameList.value.find((g) => g.cafe_game_id === gameId);
  return game ? game.game_detail.name : "";
};

const handleSubmit = async () => {
  if (
    !addSessionForm.value.table_id ||
    !addSessionForm.value.start_date ||
    !addSessionForm.value.start_time
  ) {
    ElMessage.warning("لطفاً تمام فیلدهای ضروری را پر کنید");
    return;
  }

  const sessionData: CreateSessionRequest = {
    table_id: addSessionForm.value.table_id,
    start_date: addSessionForm.value.start_date,
    start_time: addSessionForm.value.start_time,
    customer_count: addSessionForm.value.customer_count,
    games: selectedGames.value,
    reservation_id: selectedReservation.value?.reservation_id,
  };

  await submitSession(sessionData);
};

// تنظیم تاریخ و ساعت فعلی
const setCurrentDateTime = () => {
  const now = new Date();

  // تنظیم تاریخ به فرمت YYYY-MM-DD
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  addSessionForm.value.start_date = `${year}-${month}-${day}`;

  // تنظیم ساعت به فرمت HH:mm:ss
  const hours = String(now.getHours()).padStart(2, "0");
  const minutes = String(now.getMinutes()).padStart(2, "0");
  const seconds = String(now.getSeconds()).padStart(2, "0");
  addSessionForm.value.start_time = `${hours}:${minutes}:${seconds}`;
};

// تنظیم تاریخ و ساعت فعلی هنگام باز شدن مودال
watch(showAddSessionModal, (newValue) => {
  if (newValue) {
    setCurrentDateTime();
  }
});

onMounted(async () => {
  await Promise.all([fetchTables(), fetchGames(), fetchReservations()]);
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