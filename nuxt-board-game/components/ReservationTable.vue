<template>
  <div>
    <AddReservationModal
      v-model="showAddReservationModal"
      :loading="loading"
      :form="addReservationForm"
      @submit="submitReservation"
    />

    <el-table
      border
      class="rounded-3xl !w-full !text-[15px] font-medium"
      :data="reservations"
      style="width: 100%"
      v-loading="loading"
      :row-class-name="getRowClassName"
    >
      <el-table-column prop="table_number" label="شماره میز" />
      <el-table-column prop="customer_name" label="نام مشتری" />
      <el-table-column prop="customer_phone" label="شماره تماس" />
      <el-table-column prop="number_of_people" label="تعداد نفرات" />
      <el-table-column prop="start_date" label="تاریخ شروع" />
      <el-table-column prop="start_clock" label="ساعت شروع" />
      <el-table-column prop="cafe_game.game_name" label="بازی" />
      <el-table-column prop="status" label="وضعیت" />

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
import { ref, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { useFetch } from "#app";
import type { ReservationInfo, ReservationForm } from "~/types/api";

const reservations = ref<ReservationInfo[]>([]);
const loading = ref(false);

const { accessToken } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

const sortReservations = (reservations: ReservationInfo[]) => {
  return [...reservations].sort((a, b) => {
    // اگر هر دو تکمیل شده باشند، بر اساس زمان مرتب کن
    if (a.status === "تکمیل شده" && b.status === "تکمیل شده") {
      const dateA = new Date(`${a.start_date}T${a.start_clock}`);
      const dateB = new Date(`${b.start_date}T${b.start_clock}`);
      return dateB.getTime() - dateA.getTime();
    }
    // اگر یکی تکمیل شده و دیگری نه، تکمیل شده را به آخر ببر
    return a.status === "تکمیل شده" ? 1 : -1;
  });
};

const fetchReservations = async () => {
  loading.value = true;

  const token = accessToken.value || localStorage.getItem("accessToken");
  const { data, error } = await useFetch<ReservationInfo[]>(
    `${apiBase}reservations/`,
    {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  if (error.value) {
    ElMessage.error("خطا در دریافت اطلاعات رزروها");
    loading.value = false;
    return;
  }

  if (data.value) {
    reservations.value = sortReservations(data.value);
  }

  loading.value = false;
};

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
    table_number: row.table_number,
    customer_name: row.customer_name,
    customer_phone: row.customer_phone,
    number_of_people: row.number_of_people,
    start_date: row.start_date,
    start_clock: row.start_clock,
    end_date: row.end_date,
    end_clock: row.end_clock,
    status: row.status,
    created_date: row.created_date,
    created_clock: row.created_clock,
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

import { useReservation } from "~/composables/useReservation";

const {
  addReservationForm,
  showAddReservationModal,
  isEditMode,
  editingReservationId,
  openAddReservationModal,
  closeAddReservationModal,
  submitReservation,
  completeTheReservation,
} = useReservation();

const getRowClassName = ({ row }: { row: ReservationInfo }) => {
  return row.status === "تکمیل شده" ? "success-row" : "";
};
</script>

<style>
.el-table .warning-row {
  --el-table-tr-bg-color: var(--el-color-warning-light-9);
}
.el-table .success-row {
  --el-table-tr-bg-color: var(--el-color-success-light-9);
}
</style>
