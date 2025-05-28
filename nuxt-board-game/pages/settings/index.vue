<!-- pages/settings.vue -->
<template>
  <div class="w-1/3 mx-auto">
    <SettingsForm @open-password-modal="handleOpenPasswordModal" />
    <PasswordChangeModal :visible="showPasswordModal" @update:visible="handleModalVisibility" />
  </div>
</template>

<script setup>
import SettingsForm from '~/components/SettingsForm.vue';
import PasswordChangeModal from '~/components/PasswordChangeModal.vue';
import { ref } from 'vue';

const showPasswordModal = ref(false);

const handleOpenPasswordModal = () => {
  showPasswordModal.value = true;
};

const handleModalVisibility = (value) => {
  showPasswordModal.value = value;
};
</script>

<style scoped>
/* No additional styles needed as they are handled by the child components */
</style>