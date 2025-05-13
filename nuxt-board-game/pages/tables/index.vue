<template>
  <div class="p-10 ">
    <div class="flex flex-wrap gap-28 justify-start ">
      <TableCard
        v-for="table in tableList"
        :key="table.table_id"
        :table="table"
      />
    </div>
    <div>
      <AddTableModal></AddTableModal>
      <DeleteTableModal></DeleteTableModal>
    </div>
  </div>
</template>

<script setup>
import { useTable } from "~/composables/useTable";

const { tableList, fetchTables } = useTable();

onMounted(() => {
  fetchTables();
});
</script>
