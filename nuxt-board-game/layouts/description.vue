<template>
  <div class="flex">
    <Sidebar />
    <div class="flex flex-col flex-1">
      <Navbar />
      <router-view /> <!-- Where the page content (like your component) will load -->
    </div>
  </div>
</template>

<script setup>
import Sidebar from '@/components/Sidebar.vue'
import Navbar from '@/components/Navbar.vue'
</script>
