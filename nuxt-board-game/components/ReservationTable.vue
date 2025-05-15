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
      stripe
      class="rounded-3xl !w-full"
      :data="reservations"
      style="width: 100%"
      v-loading="loading"
    >
      <el-table-column prop="reservation_id" label="شناسه رزرو" width="100" />
      <el-table-column prop="customer_name" label="نام مشتری" />
      <el-table-column prop="customer_phone" label="شماره تماس" />

      <el-table-column
        prop="start_time"
        label="تاریخ شروع"
        :formatter="(_, __, row) => formatDateOnly(row.start_time)"
      />
      <el-table-column
        prop="start_time"
        label="ساعت شروع"
        :formatter="(_, __, row) => formatTimeOnly(row.start_time)"
      />
      <el-table-column prop="number_of_people" label="تعداد نفرات" />
      <el-table-column
        prop="status"
        label="وضعیت"
        :formatter="(_, __, row) => formatStatus(row.status)"
      />

      <!-- 🔧 عملیات -->
      <el-table-column label="عملیات" width="140">
        <template #default="{ row }">
          <div class="flex gap-2 justify-center">
            <el-button
              class="!rounded-full !w-10 !h-10 !p-0 !min-w-0 flex items-center justify-center"
              type="primary"
              @click="handleEdit(row)"
            >
              <Icon size="20" name="material-symbols:ink-pen-rounded" />
            </el-button>

            <el-button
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
    reservations.value = data.value;
  }

  loading.value = false;
};

onMounted(() => {
  fetchReservations();
});

const formatDateOnly = (value: string | null): string => {
  if (!value) return "---";
  try {
    const date = new Date(value);
    return new Intl.DateTimeFormat("fa-IR", {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
    }).format(date);
  } catch {
    return "نامعتبر";
  }
};

const formatTimeOnly = (value: string | null): string => {
  if (!value) return "---";
  try {
    const date = new Date(value);
    return new Intl.DateTimeFormat("fa-IR", {
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    }).format(date);
  } catch {
    return "نامعتبر";
  }
};

const formatStatus = (status: number): string => {
  switch (status) {
    case 0:
      return "لغو شده";
    case 1:
      return "فعال";
    case 2:
      return "پایان یافته";
    default:
      return "نامشخص";
  }
};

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
const editDialogVisible = ref(false);

const handleEdit = (row: any) => {
  console.log("TODO");
};

import { useReservation } from '~/composables/useReservation';

const {
    addReservationForm,
    showAddReservationModal,
    openAddReservationModal,
    closeAddReservationModal,
    submitReservation,
} = useReservation();
</script>
