<template>
  <div class="p-4">
    <DatePicker
      v-model="selectedDate"
      mode="single"
      :column="1"
      placeholder="تاریخ را انتخاب کنید"
    />
    <p>تاریخ انتخاب‌شده: {{ selectedDate }}</p>
  </div>
</template>

<script setup>
import { ref } from "vue";

const selectedDate = ref("");
</script>
