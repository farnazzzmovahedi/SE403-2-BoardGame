<template>
  <div class="p-10">
    <!-- Loading state -->
    <div v-if="isLoading" class="flex justify-center items-center">
      <Icon
        size="50"
        class="text-primary"
        name="material-symbols:hourglass-bottom"
      />
      <span class="text-grayText">در حال بارگذاری...</span>
    </div>
    
    <!-- Content -->
    <div v-else class="flex flex-wrap gap-28 justify-start">
      <TableCard
        v-for="table in tableList"
        :key="table.table_id"
        :table="table"
        :table-id="table.table_id"
      />
    </div>
    <div>
      <AddTableModal></AddTableModal>
      <DeleteTableModal></DeleteTableModal>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useTable } from "~/composables/useTable";
import { useAuth } from "~/composables/useAuth";
import { ref } from 'vue';

const { tableList, fetchTables } = useTable();
const { user, authInit } = useAuth();
const isLoading = ref(true);

onMounted(async () => {
  try {
    await authInit();
    
    if (!user.value?.cafe?.cafe_id) {
      return;
    }

    await fetchTables();
  } catch (error) {
  } finally {
    isLoading.value = false;
  }
});
</script>
