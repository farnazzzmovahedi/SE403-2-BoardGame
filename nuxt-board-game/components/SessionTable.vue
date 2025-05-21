<template>
  <div>
    <div class="flex justify-end mb-4">
      <el-button type="primary" @click="openAddSessionModal">
        <Icon name="material-symbols:add" class="ml-1" />
        افزودن سشن جدید
      </el-button>
    </div>

    <AddSessionModal
      v-model="showAddSessionModal"
      :loading="loading"
      :form="addSessionForm"
      @submit="submitSession"
    />

    <el-table
      border
      class="rounded-3xl !w-full"
      :data="sortedSessions"
      style="width: 100%"
      v-loading="loading"
      :row-class-name="getRowClassName"
    >
      <el-table-column prop="table_number" label="شماره میز" />
      <el-table-column label="تاریخ شروع">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span>{{ row.start_date }} </span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="زمان شروع">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ row.start_time }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="زمان پایان">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ row.end_time }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="تعداد مشتریان">
        <template #default="{ row }">
          {{ row.customers_num }}
        </template>
      </el-table-column>

      <el-table-column label="بازی‌ها">
        <template #default="{ row }">
          <div class="flex flex-col gap-1">
            <span v-for="game in row.games" :key="game.cafe_game_id">
              {{ game.name }}
            </span>
          </div>
        </template>
      </el-table-column>

      <el-table-column label="وضعیت">
        <template #default="{ row }">
          <el-tag :type="row.end_time ? 'success' : 'primary'">
            {{ row.end_time ? 'تکمیل شده' : 'فعال' }}
          </el-tag>
        </template>
      </el-table-column>

      <!-- 🔧 عملیات -->
      <el-table-column label="عملیات" width="200">
        <template #default="{ row }">
          <div class="flex gap-2 justify-center">
            <el-button
              v-if="!row.end_time"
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
              @click="handleDelete(row.session_id)"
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
import { onMounted, computed } from "vue";
import type { SessionListItem } from "~/types/api";
import { useSession } from "~/composables/useSession";

const {
  addSessionForm,
  showAddSessionModal,
  openAddSessionModal,
  submitSession,
  loading,
  completeSession,
  sessions,
  fetchSessions,
} = useSession();

// Sort sessions: active ones first, then completed ones
const sortedSessions = computed(() => {
  return [...sessions.value].sort((a, b) => {
    // If both are active or both are completed, maintain original order
    if ((a.end_time && b.end_time) || (!a.end_time && !b.end_time)) {
      return 0;
    }
    // Put active sessions first
    return a.end_time ? 1 : -1;
  });
});

const getRowClassName = ({ row }: { row: SessionListItem }) => {
  return row.end_time ? 'success-row' : '';
};

onMounted(() => {
  fetchSessions();
});

const handleComplete = async (row: SessionListItem) => {
  await completeSession(row);
};

const handleEdit = (row: SessionListItem) => {
  console.log("Edit session:", row);
};

const handleDelete = (id: number) => {
  console.log("Delete session:", id);
};
</script>

<style>
.el-table .warning-row {
  --el-table-tr-bg-color: var(--el-color-warning-light-9);
}
.el-table .success-row {
  --el-table-tr-bg-color: var(--el-color-success-light-9);
}
</style>