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
      <el-form-item label="نام مسئول">
        <el-input
          v-model="form.name"
          :disabled="!isEditing.name"
          placeholder="نام شما"
          autocomplete="off"
        >
          <template #suffix>
            <el-element
              @click="toggleEdit('name')"
              class="cursor-pointer flex items-center justify-center ml-6"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              ></Icon>
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Last Name field -->
      <el-form-item label="نام خانوادگی مسئول">
        <el-input
          v-model="form.lastName"
          :disabled="!isEditing.lastName"
          placeholder="نام خانوادگی شما"
          autocomplete="off"
        >
          <template #suffix>
            <el-element
              @click="toggleEdit('lastName')"
              class="cursor-pointer flex items-center justify-center ml-6"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              ></Icon>
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Username field -->
      <el-form-item label="نام کاربری">
        <el-input
          v-model="form.username"
          :disabled="!isEditing.username"
          placeholder="نام کاربری شما"
          autocomplete="off"
        >
          <template #suffix>
            <el-element
              @click="toggleEdit('username')"
              class="cursor-pointer flex items-center justify-center ml-6"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              ></Icon>
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Email field -->
      <el-form-item label="ایمیل">
        <el-input
          v-model="form.email"
          :disabled="!isEditing.email"
          placeholder="ایمیل شما"
        >
          <template #suffix>
            <el-element
              @click="toggleEdit('email')"
              class="cursor-pointer flex items-center justify-center"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              />
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Password field -->
      <el-form-item label="رمز عبور">
        <el-input
          v-model="form.password"
          type="password"
          :disabled="!isEditing.password"
          placeholder="رمز عبور"
        >
          <template #suffix>
            <el-element
              @click="toggleEdit('password')"
              class="cursor-pointer flex items-center justify-center"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              />
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Save button -->
      <el-form-item>
        <el-button
          type="primary"
          @click="save"
          class="w-full !h-10 !bg-primary hover:!bg-primary-shade-1 hover:!border-primary-shade-1 transition duration-500 ease-in-out"
        >
          ذخیره
        </el-button>
      </el-form-item>

      <!-- Logout button -->
      <el-form-item>
        <el-button
          @click="logout"
          class="w-full !h-10 !border-red-600 !text-red-600 !bg-transparent hover:!bg-red-600 hover:!text-white transition duration-500 ease-in-out"
        >
          خروج از حساب
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, watchEffect } from "vue";
import { useAuth } from "~/composables/useAuth";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { useRuntimeConfig } from "#imports";

// State and composables
const { user, logout: authLogout } = useAuth();
const router = useRouter();

const form = ref({
  name: "",
  lastName: "",
  username: "", // اضافه کردن username به فرم
  email: "",
  password: "",
});

// Editing state for each field
const isEditing = ref({
  name: false,
  lastName: false,
  username: false, // اضافه کردن username به حالت ویرایش
  email: false,
  password: false,
});

// Toggle edit mode for a specific field
const toggleEdit = (field) => {
  isEditing.value[field] = !isEditing.value[field];
};

// Fill form with user data
watchEffect(() => {
  if (user.value) {
    form.value.name = user.value.first_name || "";
    form.value.lastName = user.value.last_name || "";
    form.value.username = user.value.username || ""; // پر کردن فیلد username
    form.value.email = user.value.email || "";
    form.value.password = ""; // Password is not pre-filled
  }
});

// Save form data
const save = async () => {
  try {
    const token = localStorage.getItem("accessToken");
    if (!token) {
      console.error("توکن یافت نشد");
      return;
    }

    const config = useRuntimeConfig();
    const apiBase = config.public.apiBase;

    const userData = {
      first_name: form.value.name,
      last_name: form.value.lastName,
      username: form.value.username, // اضافه کردن username به داده‌های ارسالی
      email: form.value.email,
    };

    // Only include password if it's been changed
    if (form.value.password) {
      userData.password = form.value.password;
    }

    const { data, error } = await useFetch(`${apiBase}me/`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(userData),
    });

    if (error.value) {
      ElMessage.error("خطا در بروزرسانی اطلاعات: " + (error.value.message || ""));
    } else {
      ElMessage.success("اطلاعات با موفقیت بروزرسانی شد");

      // Update local user state with the new data
      if (data.value) {
        // Update the user in the auth store
        user.value = {
          ...user.value,
          first_name: userData.first_name,
          last_name: userData.last_name,
          username: userData.username, // به‌روزرسانی username
          email: userData.email,
        };

        // Also update in localStorage to persist changes
        if (localStorage.getItem("user")) {
          const storedUser = JSON.parse(localStorage.getItem("user"));
          localStorage.setItem(
            "user",
            JSON.stringify({
              ...storedUser,
              first_name: userData.first_name,
              last_name: userData.last_name,
              username: userData.username, // به‌روزرسانی username در localStorage
              email: userData.email,
            })
          );
        }
      }

      // Reset editing state
      Object.keys(isEditing.value).forEach((key) => {
        isEditing.value[key] = false;
      });
    }
  } catch (err) {
    console.error("خطای ناگهانی:", err);
    ElMessage.error("خطای ناگهانی در بروزرسانی اطلاعات");
  }
};

// Logout and redirect to login page
const logout = async () => {
  await authLogout();
  router.push("/login");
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