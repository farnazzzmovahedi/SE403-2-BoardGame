<template>
  <div>
    <AddReservationModal
      v-model="showAddReservationModal"
      :loading="loading"
      :form="addReservationForm"
      @submit="submitReservation"
    />

    <template v-if="!loading && reservations.length === 0">
      <div
        class="font-extrabold text-3xl top-0 flex flex-col justify-center items-center mt-20"
      >
        <Icon size="100" class="text-primary" name="material-symbols:sad-tab" />
        <h1 class="text-grayText">موردی یافت نشد</h1>
      </div>
    </template>
    <el-table
      v-else
      border
      class="rounded-3xl !w-full !text-sm font-medium"
      :data="reservations"
      style="width: 100%"
      v-loading="loading"
      :row-class-name="getRowClassName"
      :row-style="{ height: '60px' }"
    >
      <el-table-column prop="table_number" label="شماره میز">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ toPersianDigits(row.table_number) }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="customer_name" label="نام مشتری" />
      <el-table-column prop="customer_phone" label="شماره تماس">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ toPersianDigits(row.customer_phone) }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="number_of_people" label="تعداد نفرات">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ toPersianDigits(row.number_of_people) }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="start_date" label="تاریخ شروع">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ toPersianDigits(row.start_date) }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="start_clock" label="ساعت شروع">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ toPersianDigits(row.start_clock) }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="بازی‌ها" width="200">
        <template #default="{ row }">
          <el-popover placement="top" :width="300" trigger="hover">
            <template #reference>
              <el-tag type="info" class="cursor-pointer">
                {{
                  row.cafe_games?.length
                    ? `${row.cafe_games.length} بازی`
                    : row.cafe_game?.game_name
                    ? "۱ بازی"
                    : "بدون بازی"
                }}
              </el-tag>
            </template>
            <div class="games-popover">
              <!-- اگر آرایه بازی‌ها وجود داشت -->
              <template v-if="row.cafe_games && row.cafe_games.length">
                <el-card
                  v-for="game in row.cafe_games"
                  :key="game.id"
                  class="mb-2"
                >
                  <div class="flex justify-between items-center">
                    <span>{{ game.game_name }}</span>
                  </div>
                </el-card>
              </template>
              <!-- اگر فقط یک بازی داشتیم -->
              <template v-else-if="row.cafe_game?.game_name">
                <el-card class="mb-2">
                  <div class="flex justify-between items-center">
                    <span>{{ row.cafe_game.game_name }}</span>
                  </div>
                </el-card>
              </template>
              <!-- اگر بازی نداشتیم -->
              <template v-else>
                <div class="text-center py-2">بدون بازی</div>
              </template>
            </div>
          </el-popover>
        </template>
      </el-table-column>

      <el-table-column prop="status" label="وضعیت">
        <template #default="{ row }">
          <el-tag :type="row.status === 'تکمیل شده' ? 'success' : 'warning'">
            {{ row.status }}
          </el-tag>
        </template>
      </el-table-column>

      <!-- 🔧 عملیات -->
      <el-table-column label="عملیات" width="200">
        <template #default="{ row }">
          <div class="flex gap-2 justify-center">
            <el-button
              v-if="row.status !== 'تکمیل شده'"
              class="!rounded-full !w-10 !h-10 !p-0 !min-w-0 flex items-center justify-center"
              type="success"
              @click="handleComplete(row)"
            >
              <Icon size="27" name="material-symbols:check-rounded" />
            </el-button>
            <el-button
              v-if="row.status !== 'تکمیل شده'"
              class="!rounded-full !w-10 !h-10 !p-0 !min-w-0 flex items-center justify-center"
              type="primary"
              @click="handleEdit(row)"
            >
              <Icon size="20" name="material-symbols:ink-pen-rounded" />
            </el-button>
            <el-button
              v-if="row.status !== 'تکمیل شده'"
              class="!rounded-full !w-10 !h-10 !p-0 !min-w-0 flex items-center justify-center"
              type="danger"
              @click="handleDelete(row.reservation_id)"
            >
              <Icon size="18" name="material-symbols:delete" />
            </el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import type { ReservationInfo } from "~/types/api";
import { useReservation } from "~/composables/useReservation";
import { useAuth } from "~/composables/useAuth";

const { accessToken } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

const {
  addReservationForm,
  showAddReservationModal,
  isEditMode,
  editingReservationId,
  openAddReservationModal,
  submitReservation,
  completeTheReservation,
  loading,
  reservations,
  fetchReservations,
} = useReservation();

onMounted(() => {
  fetchReservations();
});

// ✅ حذف رزرو
const handleDelete = async (id: number) => {
  try {
    await ElMessageBox.confirm("آیا از حذف این رزرو مطمئن هستید؟", "هشدار", {
      confirmButtonText: "بله",
      cancelButtonText: "خیر",
      type: "warning",
    });

    const token = accessToken.value || localStorage.getItem("accessToken");
    const { error } = await useFetch(`${apiBase}reservations/${id}/`, {
      method: "DELETE",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (error.value) throw error.value;

    ElMessage.success("رزرو با موفقیت حذف شد");
    await fetchReservations();
  } catch (err) {
    if (err !== "cancel") {
      ElMessage.error("حذف رزرو با مشکل مواجه شد");
    }
  }
};

const handleEdit = (row: ReservationInfo) => {
  // مقداردهی فرم بر اساس ردیف انتخاب‌شده
  addReservationForm.value = {
    ...row,
    start_date: toGregorian(row.start_date)
  };

  // فعال کردن حالت ویرایش و ذخیره آیدی
  isEditMode.value = true;
  editingReservationId.value = (row as any).reservation_id;

  // نمایش مودال
  showAddReservationModal.value = true;
};

const handleComplete = (row: ReservationInfo) => {
  editingReservationId.value = (row as any).reservation_id;
  completeTheReservation(row);
};

const getRowClassName = ({ row }: { row: ReservationInfo }) => {
  return row.status === "تکمیل شده" ? "success-row" : "";
};

const toPersianDigits = (num: number | string) => {
  if (num === null || num === undefined) return "";
  const persianDigits = "۰۱۲۳۴۵۶۷۸۹";
  return String(num).replace(/[0-9]/g, (w) => persianDigits[parseInt(w)]);
};
</script>

<style>
.el-table .warning-row {
  --el-table-tr-bg-color: var(--el-color-warning-light-9);
}
.el-table .success-row {
  --el-table-tr-bg-color: var(--el-color-success-light-9);
}

.games-popover {
  max-height: 300px;
  overflow-y: auto;
}

.games-popover :deep(.el-card) {
  border-radius: 8px;
  transition: all 0.3s ease;
}

.games-popover :deep(.el-card:hover) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.games-popover :deep(.el-card__body) {
  padding: 8px 12px;
}
</style>
