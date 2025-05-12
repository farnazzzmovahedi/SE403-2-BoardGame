<template>
  <div class="form-container">
    <!-- Profile picture -->
    <div class="flex justify-center mb-6">
      <el-avatar
        :size="200"
        src="/images/default-avatar.png"
        class="!bg-primary"
      />
    </div>

    <!-- Form -->
    <el-form :model="form" label-position="top">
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
import { ref, watchEffect } from "vue";
import { useAuth } from "~/composables/useAuth";

const { user } = useAuth(); //← Getting user information

const form = ref({
  name: "",
  email: "",
  password: "",
});

// When the user is loaded, fill out the form.
watchEffect(() => {
  if (user.value) {
    form.value.name = `${user.value.first_name} ${user.value.last_name}`.trim();
    form.value.email = user.value.email || "";
  }
});

// Save function
const save = () => {
  console.log("form saved:", form.value);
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
