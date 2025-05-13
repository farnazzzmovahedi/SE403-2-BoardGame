<template>
  <div class="p-6">
    <!-- انتخاب بین نشست‌ها و رزروها -->
    <div class="mb-6">
      <el-button-group>
        <el-button
          :type="activeTab === 'sessions' ? 'primary' : 'default'"
          @click="activeTab = 'sessions'"
        >
          نشست‌ها
        </el-button>
        <el-button
          :type="activeTab === 'reservations' ? 'primary' : 'default'"
          @click="activeTab = 'reservations'"
        >
          رزروها
        </el-button>
      </el-button-group>
    </div>

    <!-- نمایش کامپوننت مرتبط -->
    <SessionTable v-if="activeTab === 'sessions'" />
    <ReservationTable v-else />
  </div>
</template>

<script setup>
import { ref } from 'vue';
import SessionTable from '~/components/SessionTable.vue';
import ReservationTable from '~/components/ReservationTable.vue';

const activeTab = ref('sessions');
</script>
