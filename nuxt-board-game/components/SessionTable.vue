<template>
  <el-table :data="sessions" style="width: 100%" border>
    <el-table-column prop="id" label="شناسه" width="80" />
    <el-table-column prop="tableNumber" label="شماره میز" />
    <el-table-column prop="startTime" label="زمان شروع" />
    <el-table-column prop="duration" label="مدت (دقیقه)" />
    <el-table-column prop="status" label="وضعیت" />
  </el-table>
</template>

<script setup>
import { ref } from 'vue';

const sessions = ref([
  { id: 1, tableNumber: 'A1', startTime: '10:00', duration: 60, status: 'فعال' },
  { id: 2, tableNumber: 'B3', startTime: '11:30', duration: 90, status: 'پایان یافته' },
]);
</script>
