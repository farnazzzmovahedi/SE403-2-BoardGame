<!-- pages/settings.vue -->
<template>
  <div class="p-6 w-1/3 mx-auto">
    <SettingsForm />
    <HourlyRate/>
  </div>
</template>

<script setup>
import SettingsForm from '~/components/SettingsForm.vue';
</script>

<style scoped>
/* No additional styles needed as they are handled by the child components */
</style>