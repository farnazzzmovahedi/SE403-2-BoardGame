<template>
  <div class="p-6 flex flex-col items-center">
    <!-- دکمه تعویض بین نشست‌ها و رزروها -->
    <div class="flex p-1 w-fit rounded-lg overflow-hidden bg-teal-500 ">
      <button
        @click="activeTab = 'sessions'"
        :class="[
          'px-6 py-2 text-sm font-bold transition rounded-lg',
          activeTab === 'sessions'
            ? 'bg-white text-gray-700'
            : 'text-white'
        ]"
      >
        نشست‌ها
      </button>
      <button
        @click="activeTab = 'reservations'"
        :class="[
          'px-6 py-2 text-sm font-bold transition rounded-lg',
          activeTab === 'reservations'
            ? 'bg-white text-gray-700'
            : 'text-white'
        ]"
      >
        رزروها
      </button>
    </div>

    <!-- نمایش جدول مربوطه -->
    <div class="mt-6 w-full">
      <SessionTable v-if="activeTab === 'sessions'" />
      <ReservationTable v-else />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import SessionTable from '~/components/SessionTable.vue';
import ReservationTable from '~/components/ReservationTable.vue';
import {useManagement} from '~/composables/useManagement';
const {activeTab} = useManagement();

</script>
