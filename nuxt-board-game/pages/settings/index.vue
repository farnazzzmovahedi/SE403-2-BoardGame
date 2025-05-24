<!-- pages/settings.vue -->
<template>
  <div class="w-1/3 mx-auto">
    <SettingsForm @open-password-modal="handlePasswordModal" />
    <PasswordChangeModal v-model:visible="showPasswordModal" />
  </div>
</template>

<script setup>
import SettingsForm from '~/components/SettingsForm.vue';
import PasswordChangeModal from '~/components/PasswordChangeModal.vue';
import { ref } from 'vue';

const showPasswordModal = ref(false);

const handlePasswordModal = () => {
  showPasswordModal.value = false;
};
</script>

<style scoped>
/* No additional styles needed as they are handled by the child components */
</style>