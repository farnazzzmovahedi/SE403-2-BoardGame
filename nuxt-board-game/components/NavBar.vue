<template>
  <div
    class="navbar flex items-center justify-between px-10 rounded-3xl w-full"
    style="height: 50px"
  >
    <!-- Title Section -->
    <div v-if="isAddGameModalOpen" class="text-[#282828C2] font-bold text-2xl">
      بازی جدید
    </div>
    <div v-else class="text-[#282828C2] font-bold text-2xl">
      {{ pageTitle }}
    </div>

    <!-- Tables Availability Info -->
    <div v-if="isTablesPage" class="relative w-1/2">
      <TablesAvailabilityInfo></TablesAvailabilityInfo>
    </div>

    <!-- Search Bar Section -->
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

    <!-- Action Buttons and Icons Container -->
    <div class="flex items-center gap-4">
      <!-- Delete Button (Visible on Tables Page) -->
      <button
        v-if="isTablesPage"
        class="text-red-700 w-10 h-10 rounded-full bg-white flex items-center justify-center shadow-md"
        @click="openDeleteTableModal"
      >
        <Icon name="material-symbols:delete" size="25" />
      </button>

      <button
        v-if="isManagementPage"
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center shadow-md"
        @click="
          activeTab === 'sessions'
            ? openAddSessionModal()
            : openAddReservationModal()
        "
      >
        <Icon name="material-symbols:add-circle-rounded" size="30" />
      </button>
      <!-- Add Button (Visible on Tables Page) -->
      <button
        v-if="isTablesPage"
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center shadow-md"
        @click="openTableModal"
      >
        <Icon name="material-symbols:add-circle-rounded" size="30" />
      </button>

      <!-- Save Button (Visible When Adding New Game) -->
      <button
        v-else-if="isAddGameModalOpen"
        class="text-white w-10 h-10 rounded-full bg-primary flex items-center justify-center shadow-md"
        @click="saveNewGame"
      >
        <Icon name="lets-icons:save-fill" size="30" />
      </button>

      <!-- Add Button (Visible on Boardgames or Menu Pages) -->
      <button
        v-else-if="isBoardgamesPage || isMenuPage"
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center shadow-md"
        @click="openAddGameModal"
      >
        <Icon name="material-symbols:add-circle-rounded" size="30" />
      </button>

      <!-- Back Button (Visible When Adding New Game) -->
      <button
        v-if="isAddGameModalOpen"
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center pl-1 shadow-md"
        @click="closeAddGameModal"
      >
        <Icon name="material-symbols:arrow-back-ios-new-rounded" size="28" />
      </button>

      <!-- Back Button (Visible on Member Management Page) -->
      <button
        v-if="isMemberManagementPage"
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center pl-1 shadow-md"
        @click="navigateToSettings"
      >
        <Icon name="material-symbols:arrow-back-ios-new-rounded" size="28" />
      </button>

      <!-- User Icon (Visible Only for Cafe Owner on Settings Page) -->
      <div
        v-if="isCafeOwner && isSettingsPage"
        class="relative cursor-pointer"
        @click="navigateToMemberManagement"
      >
        <div
          class="w-10 h-10 rounded-full bg-white flex items-center justify-center relative shadow-md"
        >
          <Icon
            name="fluent:people-community-12-filled"
            size="30"
            class="text-[#2bafa0]"
          />
        </div>
      </div>

      <!-- Notification Icon (Visible Unless Back Button is Shown) -->
    </div>

    <!-- Back Button for Game Detail Page -->
    <div v-if="isGameDetailPage" class="relative cursor-pointer">
      <div
        @click="router.back()"
        class="w-10 h-10 rounded-full bg-white flex items-center justify-center shadow-md hover:bg-gray-100"
      >
        <Icon
          name="material-symbols:arrow-back-ios-new-rounded"
          size="25"
          class="text-[#2bafa0]"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";
import { useRouter } from "vue-router";

import { useSearchQuery } from "~/composables/useSearchQuery";
import { useAuth } from "~/composables/useAuth";
import { useManagement } from "~/composables/useManagement";
import { useSession } from "~/composables/useSession";

const { activeTab } = useManagement();
// State and composables
const { searchQuery } = useSearchQuery();
const { isFilterBarOpen, closeFilterBar, toggleFilterBar, openFilterBar } =
  useFilterBar();
const { isAddGameModalOpen, openAddGameModal, closeAddGameModal, saveNewGame } =
  useAddGame();
const { openTableModal, openDeleteTableModal } = useTable();

// Routing
const route = useRoute();
const router = useRouter();
const { user } = useAuth();

// Computed property to check if the user is a cafe owner
const isCafeOwner = computed(() => user.value?.role === "صاحب کافه");

const isGameDetailPage = computed(() =>
  route.path.startsWith("/boardgames/game/")
);

// Computed property to check if current page is settings
const isSettingsPage = computed(() => route.path === "/settings");

// Computed property to check if current page is member management
const isMemberManagementPage = computed(
  () => route.path === "/settings/memberManagement"
);

// Page titles mapping
const pageTitles = {
  "/tables": "میزها",
  "/boardgames": "بازی‌ها",
  "/management": "مدیریت میزها",
  "/stats": "گزارش‌دهی و تحلیل",
  "/settings": "تنظیمات",
  "/settings/memberManagement": "مدیریت اعضا و کافه",
};

const pageTitle = computed(() => {
  const path = route.path;

  if (path.startsWith("/boardGames/game/")) {
    return "توضیحات بازی";
  }

  return pageTitles[path] || "داشبورد اصلی";
});

const isBoardgamesPage = computed(() => route.path === "/boardgames");
const isMenuPage = computed(() => route.path === "/menu");
const isTablesPage = computed(() => route.path === "/tables");
const isManagementPage = computed(() => route.path === "/management");

// Event handlers
const onSearchClick = () => {
  console.log("Search clicked");
};

const onFilterClick = () => {
  console.log("Filter clicked");
};

// memberManagement
const navigateToMemberManagement = () => {
  router.push("/settings/memberManagement");
};

// Navigate to settings
const navigateToSettings = () => {
  router.push("/settings");
};

import { useReservation } from "~/composables/useReservation";

const { openAddReservationModal } = useReservation();
const { openAddSessionModal } = useSession();
</script>
