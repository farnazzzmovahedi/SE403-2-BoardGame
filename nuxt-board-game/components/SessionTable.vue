<template>
  <div>
    <AddSessionModal
      v-model="showAddSessionModal"
      :loading="loading"
      :form="addSessionForm"
      @submit="submitSession"
    />

    <EditSessionModal />
    <FactorModal
      v-model="showFactorModal"
      :loading="loading"
      :form="factorForm"
      @submit="submitFactor"
      />
    <template v-if="!loading && sortedSessions.length === 0">
      <div class="font-extrabold text-3xl top-0 flex flex-col justify-center items-center mt-20">
        <Icon size="100" class="text-primary" name="material-symbols:sad-tab" />
        <h1 class="text-grayText">موردی یافت نشد</h1>
      </div>
    </template>
    <el-table
      v-else
      border
      class="rounded-3xl !w-full"
      :data="sortedSessions"
      style="width: 100%"
      v-loading="loading"
      :row-class-name="getRowClassName"
    >
      <el-table-column prop="table_number" label="شماره میز">
      <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ toPersianDigits(row.table_number) }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="تاریخ شروع">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span>{{ toPersianDigits(row.start_date) }} </span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="زمان شروع">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ toPersianDigits(row.start_time) }}
            </span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="زمان پایان">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span> {{ row.end_time ? toPersianDigits(row.end_time) : "-" }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="تعداد مشتریان">
        <template #default="{ row }">
          {{ toPersianDigits(row.customers_num) }}
        </template>
      </el-table-column>

      <el-table-column prop="games" label="بازی‌ها" width="200">
        <template #default="{ row }">
          <el-popover
            placement="top"
            :width="300"
            trigger="hover"
          >
            <template #reference>
              <el-tag type="info" class="cursor-pointer">
                {{ toPersianDigits(row.games?.length || 0) }} بازی
              </el-tag>
            </template>
            <div class="games-popover">
              <el-card v-for="game in row.games" :key="game.cafe_game_id" class="mb-2">
                <div class="flex justify-between items-center">
                  <span>{{ game.name }}</span>
                </div>
              </el-card>
            </div>
          </el-popover>
        </template>
      </el-table-column>

      <el-table-column label="وضعیت">
        <template #default="{ row }">
          <el-tag :type="row.end_time ? 'success' : 'primary'">
            {{ row.end_time ? "تکمیل شده" : "فعال" }}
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
              @click="handleComplete(row)" :loading="loading"
            >
              <Icon size="27" name="material-symbols:check-rounded" />
            </el-button>
            <el-button
              v-if="row.end_time"
              class="!rounded-full !w-10 !h-10 !p-0 !min-w-0 flex items-center justify-center"
              type="warning"
              @click="openFactorModal(row)"
              :loading="loading"
            >
              <Icon size="20" name="material-symbols:receipt-long-rounded" />
            </el-button>
            <el-button
              class="!rounded-full !w-10 !h-10 !p-0 !min-w-0 flex items-center justify-center"
              type="primary"
              @click="handleEdit(row)"
              :loading="loading"
            >
              <Icon size="20" name="material-symbols:ink-pen-rounded" />
            </el-button>
            <el-button
              class="!rounded-full !w-10 !h-10 !p-0 !min-w-0 flex items-center justify-center"
              type="danger"
              @click="handleDelete(row.session_id)"
              :loading="loading"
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
import { onMounted, computed, watch } from "vue";
import type { SessionListItem } from "~/types/api";
import { useSession } from "~/composables/useSession";
import { useAuth } from "~/composables/useAuth";
import { ElMessageBox, ElMessage } from "element-plus";
import EditSessionModal from "~/components/EditSessionModal.vue";
import FactorModal from "~/components/FactorModal.vue" // Adjust path if needed
import { reactive, ref } from "vue"
import { useFactor } from "~/composables/useFactor";
import { useRoute, useRouter } from 'vue-router'; // Import useRouter
import { useManagement } from '~/composables/useManagement'; // Import useManagement

const { fetchSessionDetail } = useSession() // Assuming you have such a method

const factorForm = reactive({
  session: null,
  discount: 0,
  invoice: null
})

const showFactorModal = ref(false)

const openFactorModal = async (row) => {
  try {
    // fetch full session detail by session_id
    const sessionDetail = await fetchSessionDetail(row.session_id)
    console.log('Session detail:', sessionDetail) // Debug log

    // Create a new factor with 0% discount
    const { createFactor } = useFactor()
    const factorData = {
      session_id: row.session_id,
      discount_percent: 0,
    }
    const invoiceData = await createFactor(factorData)
    console.log('Created invoice data:', invoiceData) // Debug log

    // Update the factor form with all data
    factorForm.session = {
      ...sessionDetail,
      id: row.session_id // Ensure we have the session ID
    }
    factorForm.discount = 0
    factorForm.invoice = invoiceData

    // Show the modal after all data is ready
    showFactorModal.value = true
  } catch (error) {
    console.error('Failed to load session detail for factor:', error)
    ElMessage.error('خطا در بارگذاری اطلاعات سشن')
  }
}

const {
  addSessionForm,
  showAddSessionModal,
  openAddSessionModal,
  submitSession,
  loading,
  completeSession,
  deleteSession,
  sessions,
  fetchSessions,
  openEditSessionModal
} = useSession();

const { authInit } = useAuth();
const { setActiveTab } = useManagement(); // Get setActiveTab from useManagement

const route = useRoute();
const router = useRouter(); // Initialize router

// Watch for route changes to handle the editSession query parameter
watch(
  () => route.query.editSession,
  async (newSessionId) => {
    if (newSessionId && typeof newSessionId === 'string') {
      setActiveTab('sessions'); // Set the "Sessions" tab as active

      // Wait for sessions to be loaded
      if (!sessions.value || sessions.value.length === 0) {
        await fetchSessions();
      }
      
      const sessionToEdit = sessions.value?.find(s => s.session_id === Number(newSessionId));
      if (sessionToEdit) {
        openEditSessionModal(sessionToEdit.session_id); // Use openEditSessionModal directly
      } else {
        ElMessage.error(`سشن با شناسه ${newSessionId} یافت نشد.`);
        console.warn(`Session with ID ${newSessionId} not found. Current sessions:`, sessions.value);
      }
      // Remove the query parameter
      router.replace({ query: {} }); // Clears all query parameters
    }
  },
  { immediate: true }
);

// Sort sessions: active ones first, then completed ones
const sortedSessions = computed(() => {
  if (!sessions.value) return [];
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
  return row.end_time ? "success-row" : "";
};

onMounted(async () => {
  try {
    await authInit();
    await fetchSessions();
  } catch (error) {
    console.error('Error initializing session table:', error);
  }
});

const handleComplete = async (row: SessionListItem) => {
  await completeSession(row);
};

const handleEdit = (row: SessionListItem) => {
  openEditSessionModal(row.session_id);
};

const handleDelete = async (id: number) => {
  try {
    await ElMessageBox.confirm(
      'آیا از حذف این سشن اطمینان دارید؟',
      'هشدار',
      {
        confirmButtonText: 'بله',
        cancelButtonText: 'خیر',
        type: 'warning',
      }
    );
    await deleteSession(id);
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Error deleting session:', error);
    }
  }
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

<style scoped>
.games-popover {
  max-height: 300px;
  overflow-y: auto;
}

.games-popover :deep(.el-card) {
  border-radius: 8px;
  transition: all 0.3s ease;
}

.games-popover :deep(.el-card:hover) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.games-popover :deep(.el-card__body) {
  padding: 8px 12px;
}
</style>
