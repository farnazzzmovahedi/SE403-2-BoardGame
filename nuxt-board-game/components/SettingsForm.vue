<!-- components/SettingsForm.vue -->
<template>
  <div class="form-container">
    <!-- Profile picture -->
    <div class="flex justify-center mb-6">
      <el-avatar :size="200" src="/images/default-avatar.png"  class="!bg-primary"/>
    </div>

    <!-- Form -->
    <el-form :model="fodfrm" label-position="top">
      <!-- Name -->
      <el-form-item label="نام مسئول">
        <el-input v-model="form.name" placeholder="نام شما" />
      </el-form-item>

      <!-- Email -->
      <el-form-item label="ایمیل">
        <el-input v-model="form.email" placeholder="ایمیل شما" />
      </el-form-item>

      <!-- Password -->
      <el-form-item label="رمز عبور">
        <el-input
          v-model="form.password"
          type="password"
          placeholder="رمز عبور"
        />
      </el-form-item>

      <!-- Save button -->
      <el-form-item>
        <el-button type="primary" @click="save" class="w-full !h-10"
          >ذخیره</el-button
        >
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref } from "vue";

// Form data
const form = ref({
  name: "علی بکائی",
  email: "ali.bokaei@gmail.com",
  password: "12345678",
});

// Save function
const save = () => {
  console.log("فرم ذخیره شد:", form.value);
  // You can add an API call here to save the data
};
</script>

<style scoped>
.form-container {
  @apply space-y-4;
}

.el-form-item__label {
  @apply text-right !important;
}
</style>
