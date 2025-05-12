<!-- components/SettingsForm.vue -->
<template>
  <div class="form-container">
    <!-- تصویر پروفایل -->
    <div class="flex justify-center mb-6">
      <el-avatar :size="100" src="https://via.placeholder.com/100" />
    </div>

    <!-- فرم -->
    <el-form :model="form" label-position="top">
      <!-- نام -->
      <el-form-item label="نام">
        <el-input v-model="form.name" placeholder="نام شما" />
      </el-form-item>

      <!-- ایمیل -->
      <el-form-item label="ایمیل">
        <el-input v-model="form.email" placeholder="ایمیل شما" />
      </el-form-item>

      <!-- رمز عبور -->
      <el-form-item label="رمز عبور">
        <el-input v-model="form.password" type="password" placeholder="رمز عبور" />
      </el-form-item>

      <!-- دکمه ذخیره -->
      <el-form-item>
        <el-button type="primary" @click="save">ذخیره</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref } from 'vue';

// داده‌های فرم
const form = ref({
  name: 'امیرحسین',
  email: 'ali.bokaei@gmail.com',
  password: ''
});

// تابع ذخیره
const save = () => {
  console.log('فرم ذخیره شد:', form.value);
  // اینجا می‌تونی یه API Call بزنی تا اطلاعات رو ذخیره کنی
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