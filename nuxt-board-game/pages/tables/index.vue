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
            <el-pagination
          v-if="tableList.length !== 0"
          background
          layout="prev, pager, next"
          :page-size="pageSize"
          :total="tableList.length"
          v-model:current-page="currentPage"
          class="absolute bottom-10 left-1/2 transform -translate-x-1/2 z-50"
          style="direction: ltr"
        />
      <div
          class="font-extrabold text-3xl top-0 flex flex-col justify-center items-center mt-20"
          v-else
        >
          <Icon
            size="100"
            class="text-primary"
            name="material-symbols:sad-tab"
          />
          <h1 class="text-grayText">موردی یافت نشد</h1>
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
