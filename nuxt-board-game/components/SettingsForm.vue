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
        <el-input
          v-model="form.name"
          :disabled="!isEditing.name"
          placeholder="نام شما"
        >
          <template #suffix>
            <el-icon @click="toggleEdit('name')" class="cursor-pointer"
              ><Icon
                class="text-[#A8ABB2]"
                size="30"
                name="material-symbols:ink-pen-sharp"
              ></Icon
            ></el-icon>
          </template>
        </el-input>
      </el-form-item>

      <!-- Email -->
      <el-form-item label="ایمیل">
        <el-input
          v-model="form.email"
          :disabled="!isEditing.email"
          placeholder="ایمیل شما"
        >
          <template #suffix>
            <el-icon @click="toggleEdit('email')" class="cursor-pointer"
              ><Icon
                class="text-[#A8ABB2]"
                size="30"
                name="material-symbols:ink-pen-sharp"
              ></Icon
            ></el-icon>
          </template>
        </el-input>
      </el-form-item>

      <!-- Password -->
      <el-form-item label="رمز عبور">
        <el-input
          v-model="form.password"
          type="password"
          :disabled="!isEditing.password"
          placeholder="رمز عبور"
        >
          <template #suffix>
            <el-icon @click="toggleEdit('password')" class="cursor-pointer"
              ><Icon
                class="text-[#A8ABB2]"
                size="30"
                name="material-symbols:ink-pen-sharp"
              ></Icon
            ></el-icon>
          </template>
        </el-input>
      </el-form-item>

      <!-- Save button -->
      <el-form-item>
        <el-button
          type="primary"
          @click="save"
          class="w-full !h-10 !bg-primary hover:!bg-primary-shade-1 hover:!border-primary-shade-1 transition duration-500 ease-in-out"
          >ذخیره</el-button
        >
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, watchEffect } from "vue";
import { useAuth } from "~/composables/useAuth";

const { user } = useAuth();

const form = ref({
  name: "",
  email: "",
  password: "",
});

// وضعیت ویرایش برای هر فیلد
const isEditing = ref({
  name: false,
  email: false,
  password: false,
});

// تابع برای فعال/غیرفعال کردن ویرایش هر فیلد
const toggleEdit = (field) => {
  isEditing.value[field] = !isEditing.value[field];
};

// پر کردن فرم از اطلاعات کاربر
watchEffect(() => {
  if (user.value) {
    form.value.name = `${user.value.first_name} ${user.value.last_name}`.trim();
    form.value.email = user.value.email || "";
  }
});

const save = () => {
  console.log("form saved:", form.value);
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
