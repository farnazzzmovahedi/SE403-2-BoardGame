<template>
  <div class="bg-ghostWhite h-screen w-screen flex items-center justify-center">
    <component
      :is="currentComponent"
      @navigate="handleNavigation"
      :resetToken="resetToken"
      :email="email"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, markRaw } from 'vue';
import LoginForm from '~/components/loginForm.vue';
import ForgotPassword from '~/components/forgot-password.vue';
import VerifyCode from '~/components/verify-code.vue';
import ResetPassword from '~/components/reset-password.vue';

// Define page meta to disable layout
definePageMeta({
  layout: false,
});

// Logout on mount
const { logout } = useAuth();
onBeforeMount(() => {
  logout();
});

// State
const resetToken = ref<string>('');
const email = ref<string>('');
const currentComponent = ref(markRaw(LoginForm));

// Component map
const components: Record<string, any> = {
  LoginForm,
  ForgotPassword,
  VerifyCode,
  ResetPassword,
};

// Handle navigation
const handleNavigation = (componentName: string) => {
  if (components[componentName]) {
    currentComponent.value = markRaw(components[componentName]);
  }
};

// Update token and email when ForgotPassword submits
const updateResetData = (token: string, emailValue: string) => {
  resetToken.value = token;
  email.value = emailValue;
};

// Expose a method for ForgotPassword to call
defineExpose({ updateResetData });
</script>

<style></style>