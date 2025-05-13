<template>
  <el-table :data="reservations" style="width: 100%" border>
    <el-table-column prop="id" label="شناسه" width="80" />
    <el-table-column prop="tableNumber" label="شماره میز" />
    <el-table-column prop="reservedBy" label="رزروکننده" />
    <el-table-column prop="date" label="تاریخ رزرو" />
    <el-table-column prop="time" label="ساعت" />
    <el-table-column prop="status" label="وضعیت" />
  </el-table>
</template>

<script setup>
import { ref } from 'vue';

const reservations = ref([
  { id: 1, tableNumber: 'A1', reservedBy: 'رضا', date: '1403/02/25', time: '15:00', status: 'در انتظار' },
  { id: 2, tableNumber: 'C2', reservedBy: 'سمیرا', date: '1403/02/26', time: '18:30', status: 'تایید شده' },
]);
</script>
