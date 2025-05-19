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
      :data="sessions"
      style="width: 100%"
      v-loading="loading"
    >
      <el-table-column prop="table_number" label="شماره میز" />
      <el-table-column prop="games" label="بازی" />
      <el-table-column prop="start_clock" label="ساعت شروع" />
      <el-table-column prop="start_clock" label="ساعت پایان" />
      <el-table-column prop="customer_name" label="نام مشتری" />
      <el-table-column prop="number_of_people" label="تعداد نفرات" />
      <el-table-column prop="status" label="وضعیت" />

      <!-- 🔧 عملیات -->
      <el-table-column label="عملیات" width="200">
        <template #default="{ row }">
          <div class="flex gap-2 justify-center">
            <el-button
              class="!rounded-full !w-10 !h-10 !p-0 !min-w-0 flex items-center justify-center"
              type="success"
              @click="handleComplete(row)"
            >
              <Icon size="27" name="material-symbols:check-rounded" />
            </el-button>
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

<script setup>
import { ref } from 'vue';

const sessions = ref([
  { id: 1, tableNumber: 'A1', startTime: '10:00', duration: 60, status: 'فعال' },
  { id: 2, tableNumber: 'B3', startTime: '11:30', duration: 90, status: 'پایان یافته' },
]);
</script>
