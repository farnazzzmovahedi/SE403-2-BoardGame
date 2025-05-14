<template>
  <div>
    <el-table :data="reservations" style="width: 100%" v-loading="loading">
      <el-table-column prop="reservation_id" label="شناسه رزرو" width="100" />
      <el-table-column prop="customer_name" label="نام مشتری" />
      <el-table-column prop="customer_phone" label="شماره تماس" />

      <el-table-column
        prop="start_time"
        label="تاریخ شروع"
        :formatter="(_, __, row) => formatDateOnly(row?.start_time ?? null)"
      />
      <el-table-column
        prop="start_time"
        label="ساعت شروع"
        :formatter="(_, __, row) => formatTimeOnly(row?.start_time ?? null)"
      />

      <!-- <el-table-column
        label="زمان پایان"
        :formatter="(_, __, row) => formatDateTime(row?.end_time ?? null)"
      />
      <el-table-column
        label="تاریخ ایجاد"
        :formatter="(_, __, row) => formatDateTime(row?.created_at ?? null)"
      /> -->
      <el-table-column
        label="وضعیت"
        :formatter="(_, __, row) => formatStatus(row?.status ?? -1)"
      />
    </el-table>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { ElMessage } from "element-plus";
import { useFetch } from "#app";
import type { ReservationInfo } from "~/types/api";

const reservations = ref<ReservationInfo[]>([]);
const loading = ref(false);

const { accessToken, user } = useAuth();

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
    console.log("رزروها:", reservations.value);
  }

  loading.value = false;
};

onMounted(() => {
  fetchReservations();
});

const formatDateOnly = (value: string | null): string => {
  if (!value) return '---'
  try {
    const date = new Date(value)
    return new Intl.DateTimeFormat('fa-IR', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit'
    }).format(date)
  } catch (e) {
    return 'نامعتبر'
  }
}

const formatTimeOnly = (value: string | null): string => {
  if (!value) return '---'
  try {
    const date = new Date(value)
    return new Intl.DateTimeFormat('fa-IR', {
      hour: '2-digit',
      minute: '2-digit',
      hour12: false
    }).format(date)
  } catch (e) {
    return 'نامعتبر'
  }
}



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
</script>
