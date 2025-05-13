<template>
  <div
    class="navbar flex items-center justify-between px-10 rounded-3xl w-full"
    style="height: 50px"
  >
    <!-- Title -->
    <div v-if="isAddGameModalOpen" class="text-[#282828C2] font-bold text-2xl">
      بازی جدید
    </div>
    <div v-else class="text-[#282828C2] font-bold text-2xl">
      {{ pageTitle }}
    </div>

    <div v-if="isTablesPage" class="relative w-1/2">
      <TablesAvailabilityInfo></TablesAvailabilityInfo>
    </div>

    <!-- Search Bar -->
    <div
      v-if="(isBoardgamesPage || isMenuPage) && !isAddGameModalOpen"
      class="relative w-1/2"
    >
      <input
        v-model="searchQuery"
        type="text"
        :placeholder="
          isBoardgamesPage ? 'جست و جوی بازی‌ها...' : 'جست و جوی غذا'
        "
        class="w-full px-10 py-2 pr-10 rounded-xl border focus:outline-none focus:ring-2 focus:ring-[#2bafa0] shadow-md"
      />

      <!-- Search Button -->
      <button
        class="absolute left-3 top-2.5 text-gray-500 hover:text-[#2bafa0] transition-colors"
        @click="onSearchClick"
      >
        <Icon name="hugeicons:search-02" size="20" />
      </button>

      <!-- Filter Button -->
      <button
        class="absolute right-3 top-2.5 text-gray-500 hover:text-[#2bafa0] transition-colors"
        @click="onFilterClick"
      >
        <Icon
          @click="toggleFilterBar"
          name="system-uicons:filtering"
          size="20"
        />
      </button>
    </div>

    <!-- Insert and Notification Buttons Container -->
    <div class="flex items-center gap-4">
      <button
        v-if="isTablesPage"
        class="text-red-700 w-10 h-10 rounded-full bg-white flex items-center justify-center shadow-md"
        @click="openDeleteTableModal"
      >
        <Icon name="material-symbols:delete" size="25" />
      </button>
      <button
        v-if="isTablesPage"
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center shadow-md"
        @click="openTableModal"
      >
        <Icon name="material-symbols:add-circle-rounded" size="30" />
      </button>
      <!-- Second Button -->
      <button
        v-else-if="isAddGameModalOpen"
        class="text-white w-10 h-10 rounded-full bg-primary flex items-center justify-center shadow-md"
        @click="saveNewGame"
      >
        <Icon name="lets-icons:save-fill" size="30" />
      </button>
      <button
        v-else-if="isBoardgamesPage || isMenuPage"
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center shadow-md"
        @click="openAddGameModal"
      >
        <Icon name="material-symbols:add-circle-rounded" size="30" />
      </button>

      <!-- First Icon -->
      <button
        v-if="isAddGameModalOpen"
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center pl-1 shadow-md"
        @click="closeAddGameModal"
      >
        <Icon name="material-symbols:arrow-back-ios-new-rounded" size="28" />
      </button>
      <div v-else class="relative cursor-pointer">
        <div
          class="w-10 h-10 rounded-full bg-white flex items-center justify-center relative shadow-md"
        >
          <Icon name="fa6-solid:bell" size="25" class="text-[#2bafa0]" />
          <span
            class="absolute top-0 left-0 bg-yellow-500 text-black text-[13px] w-5 h-5 flex items-center justify-center rounded-full"
          >
            12
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";

import { useSearchQuery } from "~/composables/useSearchQuery";

const { searchQuery } = useSearchQuery();
const { isFilterBarOpen, closeFilterBar, toggleFilterBar, openFilterBar } =
  useFilterBar();

const { isAddGameModalOpen, openAddGameModal, closeAddGameModal, saveNewGame } =
  useAddGame();

const { openTableModal, tableList, deleteTable, openDeleteTableModal } = useTable();
const route = useRoute();

const pageTitles = {
  "/dashboard": "داشبورد اصلی",
  "/tables": "میزها",
  "/boardgames": "بازی‌ها",
  "/menu": "منوی غذایی",
  "/fin": "امور مالی و فاکتورینگ",
  "/ddw": "گزارش‌دهی و تحلیل",
  "/report": "تنظیمات",
};

const pageTitle = computed(() => pageTitles[route.path] || "داشبورد اصلی");
const isBoardgamesPage = computed(() => route.path === "/boardgames");
const isMenuPage = computed(() => route.path === "/menu");
const isTablesPage = computed(() => route.path === "/tables");

const onSearchClick = () => {
  console.log("Search clicked");
  // Trigger search logic here
};

const onFilterClick = () => {
  console.log("Filter clicked");
  // Trigger filter UI/modal here
};

const onInsertClick = () => {
  console.log("Insert clicked");
  // Trigger insert logic here
};

defineProps({
  notificationCount: {
    type: Number,
    required: true,
    default: 12,
  },
});
</script>
