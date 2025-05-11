<template>
  <div class="p-10">
    <div class="flex flex-wrap gap-28 justify-start">
      <TableCard v-for="table in tables" :key="table.table_id" :table="table" />
    </div>
    <div>
      <AddTableModal></AddTableModal>
    </div>
  </div>
</template>

<script setup>
const tables = ref([
  { table_id: 1, table_number: 1, capacity: 4, status: "در دسترس" },
  { table_id: 2, table_number: 2, capacity: 6, status: "رزرو شده" },
  { table_id: 3, table_number: 3, capacity: 8, status: "در حال استفاده" },
  { table_id: 4, table_number: 4, capacity: 3, status: "در دسترس" },
]);
import { useTable } from "@/composables/useTable";

const { tableList, isModalOpen, openTableModal, setTableList } = useTable();

// مقدار اولیه (مثلاً از API)
setTableList([
  { number: "1", capacity: 4 },
  { number: "2", capacity: 2 },
]);
</script>
