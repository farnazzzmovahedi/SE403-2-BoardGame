<template>
  <div
    class="navbar flex items-center justify-between px-10 rounded-3xl w-full"
    style="height: 50px"
  >
    <!-- Title -->
    <div class="text-[#282828C2] font-bold text-2xl">
      {{ pageTitle }}
    </div>

    <!-- Search Bar -->
    <div v-if="isBoardgamesPage || isMenuPage" class="relative w-1/2">
      <input
        type="text"
        :placeholder="isBoardgamesPage ? 'جست و جوی بازی‌ها...' : 'جست و جوی غذا'"
        class="w-full px-10 py-2 pr-10 rounded-xl border border-gray-300 focus:outline-none focus:ring-2 focus:ring-[#2bafa0] shadow"
      />
      <Icon
        name="hugeicons:search-02"
        class="absolute left-3 top-2.5 text-gray-500"
        size="20"
      />
      <Icon
        name="system-uicons:filtering"
        class="absolute right-3 top-2.5 text-gray-500"
        size="20"
      />
    </div>

    <!-- Notification Icon -->
    <div class="relative cursor-pointer">
      <div
        class="w-12 h-12 rounded-full bg-white flex items-center justify-center relative"
      >
        <Icon
          name="material-symbols:notifications-rounded"
          size="40"
          class="text-[#2bafa0]"
        />
        <span
          class="absolute top-0 left-0 bg-yellow-500 text-black text-[13px] w-5 h-5 flex items-center justify-center rounded-full"
        >
          12
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const pageTitles = {
  '/dashboard': 'داشبورد اصلی',
  '/tables': 'میزها',
  '/boardgames': 'بازی‌ها',
  '/menu': 'منوی غذایی',
  '/fin': 'امور مالی و فاکتورینگ',
  '/ddw': 'گزارش‌دهی و تحلیل',
  '/report': 'تنظیمات'
}

const pageTitle = computed(() => pageTitles[route.path] || 'داشبورد اصلی')
const isBoardgamesPage = computed(() => route.path === '/boardgames')
const isMenuPage = computed(() => route.path === '/menu')
</script>
