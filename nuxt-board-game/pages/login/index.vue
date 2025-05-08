<template>
  <div class="bg-ghostWhite h-screen w-screen flex items-center justify-center">
    <component :is="currentComponent" @navigate="handleNavigation" />
  </div>
</template>

<script setup>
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
onMounted(() => {
  logout();
});

// Reactive state to track the current component
const currentComponent = ref(markRaw(LoginForm));

// Map component names to their respective components
const components = {
  LoginForm,
  ForgotPassword,
  VerifyCode,
  ResetPassword,
};

// Handle navigation between components
const handleNavigation = (componentName) => {
  if (components[componentName]) {
    currentComponent.value = markRaw(components[componentName]);
  }
};
</script>

<style></style>