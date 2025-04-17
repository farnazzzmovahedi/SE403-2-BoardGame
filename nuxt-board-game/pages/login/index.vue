<template>
  <div
    class="bg-ghostWhite h-screen w-screen flex items-center justify-center"
  >
    <LoginForm></LoginForm>
  </div>
</template>

<script setup>
definePageMeta({
  layout: false,
});

const { logout } = useAuth()

onMounted(() => {
  logout()
})
</script>

<style></style>
