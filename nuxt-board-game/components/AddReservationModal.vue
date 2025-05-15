<template>
  <el-dialog
    v-model="showAddReservationModal"
    title="رزرو جدید"
    width="600px"
    @close="closeAddReservationModal"
  >
    <div class="flex flex-col gap-4">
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

        <el-form-item label="تاریخ شروع">
          <el-date-picker
            v-model="addReservationForm.start_date"
            type="date"
            placeholder="تاریخ شروع"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>

        <el-form-item label="ساعت شروع">
          <el-time-picker
            v-model="addReservationForm.start_clock"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="ساعت شروع"
          />
        </el-form-item>

        <el-form-item label="تاریخ پایان (اختیاری)">
          <el-date-picker
            v-model="addReservationForm.end_date"
            type="date"
            placeholder="تاریخ پایان"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>

        <el-form-item label="ساعت پایان (اختیاری)">
          <el-time-picker
            v-model="addReservationForm.end_clock"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="ساعت پایان"
          />
        </el-form-item>

        <el-form-item label="میز انتخابی">
          <el-select
            v-model="addReservationForm.table_number"
            placeholder="انتخاب میز"
          >
            <el-option
              v-for="table in tables"
              :key="table.table_id"
              :label="`میز ${table.table_number} - ظرفیت ${table.capacity}`"
              :value="table.table_number"
              :disabled="table.status !== 'free'"
            />
          </el-select>
        </el-form-item>
      </el-form>

      <div class="bg-gray-100 p-3 rounded-md">
        <h4 class="font-bold mb-2">لیست میزها</h4>
        <div class="grid grid-cols-2 gap-2">
          <div
            v-for="table in tables"
            :key="table.table_id"
            class="p-2 rounded-md border"
            :class="{
              'bg-green-100 border-green-500': table.status === 'free',
              'bg-red-100 border-red-500': table.status !== 'free',
            }"
          >
            <p>میز: {{ table.table_number }}</p>
            <p>ظرفیت: {{ table.capacity }}</p>
            <p>وضعیت: {{ table.status === "free" ? "آزاد" : "اشغال" }}</p>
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
import type { TableInfo } from "~/types/api";

const {
  addReservationForm,
  showAddReservationModal,
  closeAddReservationModal,
  submitReservation,
  loading,
} = useReservation();

const tables = ref<TableInfo[]>([]);

const { accessToken } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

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

onMounted(fetchTables);
</script>
