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
      stripe
      class="rounded-3xl !w-full"
      :data="sessions"
      style="width: 100%"
      v-loading="loading"
    >
      <el-table-column prop="table_number" label="شماره میز" />
      <el-table-column label="بازی‌ها">
        <template #default="{ row }">
          <div class="flex flex-col gap-1">
            <span v-for="game in row.games" :key="game.cafe_game_id">
              {{ game.game_detail.name }}
            </span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="مشتریان">
        <template #default="{ row }">
          <div class="flex flex-col gap-1">
            <span v-for="customer in row.customers" :key="customer.name">
              {{ customer.name }}
            </span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="زمان">
        <template #default="{ row }">
          <div class="flex flex-col">
            <span>شروع: {{ row.start_clock }}</span>
            <span v-if="row.end_clock">پایان: {{ row.end_clock }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="number_of_people" label="تعداد نفرات" />
      <el-table-column prop="status" label="وضعیت">
        <template #default="{ row }">
          <el-tag :type="row.status === 'فعال' ? 'success' : 'info'">
            {{ row.status }}
          </el-tag>
        </template>
      </el-table-column>

      <!-- 🔧 عملیات -->
      <el-table-column label="عملیات" width="200">
        <template #default="{ row }">
          <div class="flex gap-2 justify-center">
            <el-button
              v-if="row.status === 'فعال'"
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

<script setup lang="ts">
import { ref } from 'vue';
import type { SessionInfo } from '~/types/api';
import { useSession } from '~/composables/useSession';

const {
  addSessionForm,
  showAddSessionModal,
  openAddSessionModal,
  submitSession,
  loading,
  completeSession
} = useSession();

const sessions = ref<SessionInfo[]>([
  {
    table_number: "1",
    customer_name: "علی محمدی",
    start_date: "2024-03-20",
    start_clock: "14:00",
    end_date: null,
    end_clock: null,
    number_of_people: 4,
    status: "فعال",
    games: [
      {
        cafe_game_id: 1,
        cafe: 1,
        game: "1",
        game_detail: {
          game_id: 1,
          name: "کاتان",
          year_published: "1995",
          min_players: 3,
          max_players: 4,
          play_time_minutes: 120,
          min_age: 10,
          description: "بازی استراتژیک کاتان",
          users_rated: 1000,
          rating_average: 4.5,
          bgg_rank: 1,
          complexity_average: "2.5",
          owned_users: 500,
          mechanics: ["استراتژی", "مذاکره"],
          domains: ["بازی‌های رومیزی"]
        },
        count: 2,
        in_use: 1
      }
    ],
    customers: [
      {
        name: "علی محمدی",
        session: {} as SessionInfo,
        arrive_date: "2024-03-20",
        arrive_clock: "14:00",
        exit_date: "",
        exit_clock: ""
      },
      {
        name: "رضا احمدی",
        session: {} as SessionInfo,
        arrive_date: "2024-03-20",
        arrive_clock: "14:05",
        exit_date: "",
        exit_clock: ""
      }
    ]
  },
  {
    table_number: "2",
    customer_name: "سارا کریمی",
    start_date: "2024-03-20",
    start_clock: "13:00",
    end_date: "2024-03-20",
    end_clock: "15:00",
    number_of_people: 3,
    status: "پایان یافته",
    games: [
      {
        cafe_game_id: 2,
        cafe: 1,
        game: "2",
        game_detail: {
          game_id: 2,
          name: "مونوپولی",
          year_published: "1935",
          min_players: 2,
          max_players: 8,
          play_time_minutes: 180,
          min_age: 8,
          description: "بازی مونوپولی",
          users_rated: 2000,
          rating_average: 4.0,
          bgg_rank: 2,
          complexity_average: "2.0",
          owned_users: 1000,
          mechanics: ["استراتژی", "اقتصاد"],
          domains: ["بازی‌های رومیزی"]
        },
        count: 3,
        in_use: 1
      }
    ],
    customers: [
      {
        name: "سارا کریمی",
        session: {} as SessionInfo,
        arrive_date: "2024-03-20",
        arrive_clock: "13:00",
        exit_date: "2024-03-20",
        exit_clock: "15:00"
      }
    ]
  }
]);

const handleComplete = async (row: SessionInfo) => {
  await completeSession(row);
};

const handleEdit = (row: SessionInfo) => {
  console.log('Edit session:', row);
};

const handleDelete = (id: number) => {
  console.log('Delete session:', id);
};
</script>



