<template>
  <div
    class="relative rounded-xl border-2 shadow-md transition-all text-white font-bold group flex flex-col-reverse"
    :class="tableColor"
    :style="{
      width: `${width}px`,
      height: '150px',
    }"
    @click="handleTableClick"
  >
    <!-- Table number -->
    <div
      class="absolute inset-0 flex items-center justify-center transition-all duration-300"
    >
      <span
        class="text-lg transition-all duration-300 group-hover:opacity-0"
        :class="textColor"
      >
        میز شماره {{ toPersianDigits(table.table_number) }}
      </span>
      <span
        class="absolute text-2xl opacity-0 left-3 top-2 transition-all duration-300 group-hover:opacity-100"
        :class="textColor"
      >
        {{ toPersianDigits(table.table_number) }}
      </span>
    </div>

    <!-- Table Information -->
    <div
      class="absolute inset-0 flex flex-col items-center justify-center opacity-0 group-hover:opacity-100 transition-all duration-300 z-10"
    >
      <div
        v-if="sessionData && sessionData.length > 0"
        class="transform translate-y-4 group-hover:translate-y-0 transition-all duration-300 w-full px-5"
      >
        <p class="text-sm mb-2 text-center bg-black/20 py-2 px-3 rounded-md">
          {{ toPersianDigits(elapsedTimeString) }}
        </p>

        <div class="relative">
          <p
            class="text-sm mb-2 text-center bg-black/20 py-2 px-3 rounded-md whitespace-nowrap overflow-hidden text-ellipsis max-w-full cursor-pointer"
            @mouseenter="showGamesPopover = true"
            @mouseleave="showGamesPopover = false"
          >
            بازی ها: {{ sessionGamesText }}
          </p>

          <!-- Games popover -->
          <div
            v-if="showGamesPopover && sessionData[0]?.games?.length > 1"
            class="absolute z-20 left-0 right-0 bg-gray-800 rounded-md py-3 px-4 text-sm shadow-lg"
            @mouseenter="showGamesPopover = true"
            @mouseleave="showGamesPopover = false"
          >
            <div
              class="font-bold border-b border-gray-600 pb-2 mb-2 text-center"
            >
              لیست بازی ها:
            </div>
            <div
              v-for="(game, index) in sessionData[0].games"
              :key="index"
              class="mb-2 px-2 py-1 bg-black/20 rounded-md"
            >
              {{ game.name }}
            </div>
          </div>
        </div>

        <p class="text-sm text-center bg-black/20 py-2 px-3 rounded-md">
          مشتریان: {{ toPersianDigits(sessionData[0].customers_num) }} از
          {{ toPersianDigits(table.capacity) }} نفر
        </p>
      </div>
      <div
        v-else
        class="transform translate-y-4 group-hover:translate-y-0 transition-all duration-300 w-full px-5"
      >
        <p class="text-sm text-center bg-black/20 py-2 px-3 rounded-md">
          ظرفیت میز: {{ toPersianDigits(table.capacity) }} نفره
        </p>
      </div>
    </div>

    <!-- صندلی‌ها -->
    <template v-for="(seat, index) in seatPositions" :key="index">
      <div
        class="absolute chair-container"
        :style="seat"
        :class="{ 'rotate-180': seat.isBottom }"
      >
        <!-- پشتی صندلی -->
        <div class="chair-back bg-gray-400 rounded-t-lg"></div>
        <!-- نشیمنگاه صندلی -->
        <div class="chair-seat bg-gray-300 rounded-md"></div>
      </div>
    </template>

    <div
      v-if="tableReservation && tableReservation.status"
      class="reservation-info mt-2 p-2 justify-center rounded-md flex items-center mb-1"
    >
      <Icon
        size="15"
        class="text-yellow-400 mr-1 -ml-3"
        name="iconoir:warning-triangle-solid"
      ></Icon>
      <span class="text-xs font-normal text-gray-500">
        رزرو ساعت {{ toPersianDigits(tableReservation.start_clock) }}
      </span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import { useTable } from "~/composables/useTable";
import { Warning } from "@element-plus/icons-vue";
import { useReservation } from "~/composables/useReservation";
import { useRouter } from "vue-router";

const props = defineProps<{
  tableId: number;
  table: {
    table_number: string;
    capacity: number;
    status: string;
  };
}>();

const { fetchTableSession } = useTable();
const { upcomingReservations, fetchTableReservations } = useReservation();
const sessionData = ref(null);
const elapsedSeconds = ref(0);
const intervalId = ref(null);
const showGamesPopover = ref(false);
const router = useRouter();

const width = computed(() => 200 + props.table.capacity * 20);
const textColor = computed(() => {
  switch (props.table.status) {
    case "در دسترس":
      return "text-gray-500";
    case "رزرو شده":
      return "text-gray-500";
    case "در حال استفاده":
      return "text-white";
    default:
      return "bg-gray-400";
  }
});
const tableColor = computed(() => {
  switch (props.table.status) {
    case "در دسترس":
      return "border-primary";
    case "رزرو شده":
      return "border-yellow-500";
    case "در حال استفاده":
      return "bg-primary cursor-pointer";
    default:
      return "bg-gray-400";
  }
});

// قرارگیری صندلی‌ها در لبه‌ها (بالا و پایین به طور متناوب)
const seatPositions = computed(() => {
  const positions = [];
  const seatSpacing = width.value / (Math.ceil(props.table.capacity / 2) + 1);

  for (let i = 0; i < props.table.capacity; i++) {
    const isTop = i % 2 === 0; // یک در میان بالا و پایین
    const left = seatSpacing * (Math.floor(i / 2) + 1) - 20;
    const top = isTop ? -45 : 157; // فاصله بیشتر برای بالا

    positions.push({
      left: `${left}px`,
      top: `${top}px`,
      isBottom: !isTop,
    });
  }

  return positions;
});

const elapsedTimeString = computed(() => {
  if (!sessionData.value || sessionData.value.length === 0) return "";

  const hours = Math.floor(elapsedSeconds.value / 3600);
  const minutes = Math.floor((elapsedSeconds.value % 3600) / 60);
  const seconds = elapsedSeconds.value % 60;

  return `مدت زمان نشست: ${hours.toString().padStart(2, "0")}:${minutes
    .toString()
    .padStart(2, "0")}:${seconds.toString().padStart(2, "0")}`;
});

const sessionGamesText = computed(() => {
  if (
    !sessionData.value ||
    !sessionData.value[0]?.games ||
    sessionData.value[0].games.length === 0
  ) {
    return "بدون بازی";
  }

  return sessionData.value[0].games.map((game) => game.name).join(", ");
});

const tableReservation = computed(() => {
  return upcomingReservations.value[props.tableId];
});

const loadSessionData = async () => {
  if (props.table.status === "در حال استفاده" && props.tableId) {
    // Changed props.table.table_id to props.tableId
    try {
      const data = await fetchTableSession(props.tableId); // Changed props.table.table_id to props.tableId
      sessionData.value = data;

      if (data && data.length > 0) {
        // Start the timer
        startTimer();
      }
    } catch (error) {
      console.error("Error loading session data:", error);
    }
  }
};

const startTimer = () => {
  if (sessionData.value && sessionData.value.length > 0) {
    // Parse start time from API (format: "HH:MM")
    const startTimeStr = sessionData.value[0].start_time;
    const [startHours, startMinutes] = startTimeStr.split(":").map(Number);

    // Get current time
    const now = new Date();
    const todayStart = new Date(now);
    todayStart.setHours(startHours, startMinutes, 0, 0);

    // Calculate elapsed seconds
    elapsedSeconds.value = Math.floor((now - todayStart) / 1000);
    if (elapsedSeconds.value < 0) {
      elapsedSeconds.value = 0;
    }

    // Update timer every second
    intervalId.value = setInterval(() => {
      elapsedSeconds.value++;
    }, 1000);
  }
};

const handleTableClick = () => {
  if (props.table.status === "در حال استفاده") {
    router.push({
      path: "/management", // مسیر کامپوننت مقصد
      query: { session: sessionData.value[0].session_id }, // ارسال شماره میز به عنوان کوئری پارامتر 'table'
    });
  }
};

onMounted(async () => {
  await loadSessionData();
  await fetchTableReservations(props.tableId); // Ensure this uses props.tableId if it's for the specific table card
});

onBeforeUnmount(() => {
  if (intervalId.value) {
    clearInterval(intervalId.value);
  }
});
</script>

<style scoped>
.chair-container {
  width: 32px;
  height: 35px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.chair-back {
  width: 24px;
  height: 14px;
  margin-bottom: 2px;
}

.chair-seat {
  width: 28px;
  height: 20px;
}

.chair-container:hover {
  transform: scale(1.05);
  transition: transform 0.2s ease;
}

.chair-container.rotate-180 {
  transform: rotate(180deg);
}

.chair-container.rotate-180:hover {
  transform: rotate(180deg) scale(1.05);
}
</style>
