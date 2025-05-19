<!-- pages/settings.vue -->
<template>
  <div class="settings-page">
    <!-- <h1 class="text-right text-2xl mb-6">تنظیمات</h1> -->
    <SettingsForm />
    <HourlyRate/>
  </div>
</template>

<script setup>
import SettingsForm from '~/components/SettingsForm.vue';
</script>

<style scoped>
.settings-page {
  @apply p-6  max-w-md mx-auto;
}
</style>