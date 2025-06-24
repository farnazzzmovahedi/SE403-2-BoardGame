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
import { useRoute } from 'vue-router';
import { onMounted } from 'vue';

const route = useRoute();
import SessionTable from '~/components/SessionTable.vue';
import ReservationTable from '~/components/ReservationTable.vue';
import {useManagement} from '~/composables/useManagement';
import {useSession} from '~/composables/useSession';

const {
  openEditSessionModal
} = useSession();
const {activeTab, setActiveTab} = useManagement();

// تابعی که می‌خواهید با شماره میز فراخوانی شود
const openEditSession = (currentTableNumber) => {
  if (currentTableNumber) {
    console.log(`در حال بارگذاری اطلاعات برای میز شماره: ${currentTableNumber}`);
    // در اینجا می‌توانید API کال بزنید یا هر عملیات دیگری انجام دهید
  }
};

onMounted(() => {
  // دسترسی به شماره میز هنگام بارگذاری کامپوننت

  const querySessionId = route.query.session;
  if (querySessionId) {
    setActiveTab("sessions")
    openEditSessionModal(querySessionId)
  }
});


</script>
