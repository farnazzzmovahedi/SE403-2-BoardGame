<template>
  <div class="flex flex-col h-screen w-screen p-6">
  <div class="absolute ">
    <ThemeSwitch></ThemeSwitch>
  </div>
    <div class="p-10 h-max flex-1">
      <!-- Default slot instead of named slot -->
      <slot></slot>
    </div>
  </div>
</template>

<script setup></script>

<style scoped></style>
