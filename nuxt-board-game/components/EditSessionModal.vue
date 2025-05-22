<template>
  <el-dialog
    v-model="showEditSessionModal"
    title="ویرایش سشن"
    width="80%"
    :close-on-click-modal="false"
    direction="rtl"
  >
    <div v-if="currentSessionDetail" class="edit-session-form">
      <div class="session-info mb-6 p-4 bg-gray-50 rounded-lg">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <strong>شماره میز:</strong> {{ currentSessionDetail.table_number }}
          </div>
          <div>
            <strong>تاریخ شروع:</strong> {{ currentSessionDetail.start_date }}
          </div>
          <div>
            <strong>زمان شروع:</strong> {{ currentSessionDetail.start_time }}
          </div>
        </div>
      </div>

      <!-- بخش بازی‌ها -->
      <div class="games-section mb-6">
        <h3 class="text-lg font-bold mb-3">بازی‌ها</h3>
        <div class="selected-games mb-4">
          <el-tag
            v-for="gameId in editSessionForm.games"
            :key="gameId"
            closable
            class="ml-2 mb-2"
            @close="removeGame(gameId)"
          >
            {{ getGameName(gameId) }}
          </el-tag>
          <div v-if="editSessionForm.games.length === 0" class="text-gray-500">
            هیچ بازی انتخاب نشده است
          </div>
        </div>

        <div class="add-game">
          <el-autocomplete
            v-model="gameSearchQuery"
            :fetch-suggestions="searchGames"
            placeholder="جستجوی بازی..."
            class="w-full"
            @select="handleGameSelect"
          >
            <template #default="{ item }">
              <div class="flex justify-between">
                <span>{{ item.name || item.game }}</span>
                <span class="text-gray-400"
                  >{{ item.count - item.in_use }} موجود</span
                >
              </div>
            </template>
          </el-autocomplete>
        </div>
      </div>

      <!-- بخش مشتریان -->
      <div class="customers-section">
        <div class="flex justify-between items-center mb-3">
          <h3 class="text-lg font-bold">مشتریان</h3>
          <el-button type="primary" @click="addCustomer">
            <Icon name="material-symbols:add" class="ml-1" /> افزودن مشتری
          </el-button>
        </div>

        <el-table :data="editSessionForm.customers" border class="w-full">
          <el-table-column label="نام" min-width="200">
            <template #default="{ row }">
              <el-input v-model="row.name" placeholder="نام مشتری" />
            </template>
          </el-table-column>
          <el-table-column label="زمان ورود" min-width="180">
            <template #default="{ row }">
              {{ formatDateTime(row.join_time) }}
            </template>
          </el-table-column>
          <el-table-column label="زمان خروج" min-width="180">
            <template #default="{ row }">
              <div v-if="row.leave_time">
                {{ formatDateTime(row.leave_time) }}
                <el-button
                  type="text"
                  class="mr-2"
                  @click="clearCustomerLeaveTime(row.customer_id)"
                >
                  <Icon name="material-symbols:refresh" />
                </el-button>
              </div>
              <el-button
                v-else
                type="primary"
                size="small"
                @click="setCustomerLeaveTime(row.customer_id)"
              >
                ثبت زمان خروج
              </el-button>
            </template>
          </el-table-column>
          <el-table-column label="عملیات" width="100">
            <template #default="{ row }">
              <el-button
                type="danger"
                size="small"
                @click="removeCustomer(row.customer_id)"
              >
                <Icon name="material-symbols:delete" />
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
    <div v-else class="flex justify-center items-center h-40">
      <el-empty
        description="در حال بارگذاری اطلاعات..."
        v-if="loading"
      ></el-empty>
      <el-empty description="اطلاعات سشن یافت نشد" v-else></el-empty>
    </div>

    <template #footer>
      <div class="dialog-footer">
        <el-button @click="closeEditSessionModal">انصراف</el-button>
        <el-button type="primary" @click="submitForm" :loading="loading">
          ذخیره تغییرات
        </el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from "vue";
import type { GameItemResponse } from "~/types/api";
import { useSession } from "~/composables/useSession";
import { useAuth } from "~/composables/useAuth";
import { ElMessage } from "element-plus";

const {
  editSessionForm,
  showEditSessionModal,
  currentSessionDetail,
  loading,
  closeEditSessionModal,
  updateSession,
  addCustomerToSession,
  removeCustomerFromSession,
  setCustomerLeaveTime,
  clearCustomerLeaveTime,
} = useSession();

const gameSearchQuery = ref("");
const gameList = ref<GameItemResponse[]>([]);

// Fetch game list on component mount
onMounted(async () => {
  await fetchGameList();
});

const fetchGameList = async () => {
  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;
  const { accessToken } = useAuth();
  const token = accessToken.value || localStorage.getItem("accessToken");

  const { data, error } = await useFetch(`${apiBase}games/`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (error.value) {
    ElMessage.error("خطا در دریافت لیست بازی‌ها");
  } else {
    gameList.value = data.value as GameItemResponse[];
    console.log("Game list loaded:", gameList.value);
  }
};

const getGameName = (gameId: number) => {
  const game = gameList.value.find((g) => g.cafe_game_id === gameId);
  if (game) {
    return game.game_detail.name || `بازی ${gameId}`;
  }

  return `بازی ${gameId}`;
};

const searchGames = (query: string, callback: (results: any[]) => void) => {
  const results = query
    ? gameList.value.filter(
        (game) =>
          (game.game_detail.name || game.game)
            .toLowerCase()
            .includes(query.toLowerCase()) &&
          !editSessionForm.value.games.includes(game.cafe_game_id) &&
          game.count - game.in_use > 0
      )
    : [];
  callback(results);
};

const handleGameSelect = (item: any) => {
  if (!editSessionForm.value.games.includes(item.cafe_game_id)) {
    editSessionForm.value.games.push(item.cafe_game_id);
  }
  gameSearchQuery.value = "";
};

const removeGame = (gameId: number) => {
  editSessionForm.value.games = editSessionForm.value.games.filter(
    (id) => id !== gameId
  );
};

const addCustomer = () => {
  addCustomerToSession();
};

const removeCustomer = (customerId: number) => {
  removeCustomerFromSession(customerId);
};

const formatDateTime = (dateTimeStr: string) => {
  if (!dateTimeStr) return "";

  try {
    // Handle ISO 8601 format (e.g., "2025-05-22T23:29:34Z")
    if (dateTimeStr.includes("T") && dateTimeStr.includes("Z")) {
      const date = new Date(dateTimeStr);
      return date.toLocaleTimeString("en-US", {
        hour12: false,
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      });
    }
    
    // For old format that already includes colons
    if (dateTimeStr.includes(":")) {
      return dateTimeStr;
    }

    // Fallback for any other format
    const date = new Date(dateTimeStr);
    return date.toLocaleTimeString("en-US", {
      hour12: false,
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
  } catch (e) {
    console.error("Error formatting date:", e);
    return dateTimeStr;
  }
};

const submitForm = () => {
  updateSession(editSessionForm.value);
};
</script>

<style scoped>
.edit-session-form {
  max-height: 70vh;
  overflow-y: auto;
  padding: 0 10px;
}
</style>
