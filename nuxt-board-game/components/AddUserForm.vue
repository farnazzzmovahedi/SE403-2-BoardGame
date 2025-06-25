<template>
  <div class="bg-white shadow space-y-4 w-[30%] p-12 rounded-[40px] h-full">
    <h2 class="text-lg font-semibold mb-4">افزودن کارمند جدید</h2>
    <el-form
      :model="form"
      label-position="top"
      :rules="rules"
      ref="formRef"
      autocomplete="off"
    >
      <el-form-item label="نام کاربری" prop="username">
        <el-input
          v-model="form.username"
          placeholder="نام کاربری"
          class="text-right"
          autocomplete="off"
        >
          <template #suffix>
            <el-icon class="text-gray-400">
              <User />
            </el-icon>
          </template>
        </el-input>
      </el-form-item>

      <el-form-item label="نام" prop="first_name">
        <el-input
          v-model="form.first_name"
          placeholder="نام"
          class="text-right"
          autocomplete="off"
        >
          <template #suffix>
            <el-icon class="text-gray-400">
              <User />
            </el-icon>
          </template>
        </el-input>
      </el-form-item>

      <el-form-item label="نام خانوادگی" prop="last_name">
        <el-input
          v-model="form.last_name"
          placeholder="نام خانوادگی"
          class="text-right"
          autocomplete="off"
        >
          <template #suffix>
            <el-icon class="text-gray-400">
              <User />
            </el-icon>
          </template>
        </el-input>
      </el-form-item>

      <el-form-item label="ایمیل" prop="email">
        <el-input
          v-model="form.email"
          placeholder="ایمیل"
          class="text-right"
          autocomplete="off"
        >
          <template #suffix>
            <el-icon class="text-gray-400">
              <Message />
            </el-icon>
          </template>
        </el-input>
      </el-form-item>

      <el-form-item label="رمز عبور" prop="password">
        <el-input
          v-model="form.password"
          type="password"
          placeholder="رمز عبور"
          class="text-right"
          autocomplete="off"
        >
          <template #suffix>
            <el-icon class="text-gray-400">
              <Lock />
            </el-icon>
          </template>
        </el-input>
      </el-form-item>

      <el-form-item label="تکرار رمز عبور" prop="password_confirm">
        <el-input
          v-model="form.password_confirm"
          type="password"
          placeholder="تکرار رمز عبور"
          class="text-right"
          autocomplete="new-password"
        >
          <template #suffix>
            <el-icon class="text-gray-400">
              <Lock />
            </el-icon>
          </template>
        </el-input>
      </el-form-item>

      <el-form-item>
        <el-button
          type="primary"
          @click="submitForm"
          :loading="loading"
          class="w-full !h-12 !bg-primary hover:!bg-primary-shade-1 hover:!border-primary-shade-1 transition duration-500 ease-in-out"
        >
          ذخیره
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { User, Message, Lock } from "@element-plus/icons-vue";
import { useRuntimeConfig } from "#imports";
import { useAuth } from "~/composables/useAuth";
import type { NewEmployeeRequest } from "~/types/api";

const emit = defineEmits<{
  (e: 'memberAdded', member: { id: number; first_name: string; last_name: string; email: string }): void
}>();

const { accessToken } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;
const formRef = ref(null);

const form = ref<NewEmployeeRequest>({
  username: "",
  email: "",
  password: "",
  password_confirm: "",
  first_name: "",
  last_name: "",
});
const loading = ref(false);

// Validation rules for form fields
const rules = ref({
  username: [
    {
      required: true,
      message: "لطفاً نام کاربری را وارد کنید",
      trigger: "blur",
    },
    {
      min: 3,
      message: "نام کاربری باید حداقل ۳ کاراکتر باشد",
      trigger: "blur",
    },
    {
      pattern: /^[a-zA-Z0-9_-]+$/,
      message: "نام کاربری فقط می‌تواند شامل حروف، اعداد، - و _ باشد",
      trigger: "blur",
    },
  ],
  email: [
    { required: true, message: "لطفاً ایمیل را وارد کنید", trigger: "blur" },
    { type: "email", message: "لطفاً ایمیل معتبر وارد کنید", trigger: "blur" },
  ],
  password: [
    { required: true, message: "لطفاً رمز عبور را وارد کنید", trigger: "blur" },
    { min: 6, message: "رمز عبور باید حداقل ۶ کاراکتر باشد", trigger: "blur" },
  ],
  password_confirm: [
    {
      required: true,
      message: "لطفاً تکرار رمز عبور را وارد کنید",
      trigger: "blur",
    },
    {
      validator: (rule, value, callback) => {
        if (value !== form.value.password) {
          callback(new Error("تکرار رمز عبور با رمز عبور مطابقت ندارد"));
        } else {
          callback();
        }
      },
      trigger: "blur",
    },
  ],
  first_name: [
    { required: true, message: "لطفاً نام را وارد کنید", trigger: "blur" },
    {
      max: 150,
      message: "نام نمی‌تواند بیشتر از ۱۵۰ کاراکتر باشد",
      trigger: "blur",
    },
  ],
  last_name: [
    {
      required: true,
      message: "لطفاً نام خانوادگی را وارد کنید",
      trigger: "blur",
    },
    {
      max: 150,
      message: "نام خانوادگی نمی‌تواند بیشتر از ۱۵۰ کاراکتر باشد",
      trigger: "blur",
    },
  ],
});

// Submit form data to API
const submitForm = async () => {
  const token = accessToken.value || localStorage.getItem("accessToken");

  formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true;
      try {
        const response = await useFetch<NewEmployeeRequest>(`${apiBase}employees/`, {
          method: "POST",
          body: form.value,
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        });

        if (response.error.value) {
          let errorMessage = "خطا در ثبت کارمند";
          const errorData = response.error.value.data;
          console.error("Error response from server:", errorData);

          if (errorData) {
            if (typeof errorData === "string") {
              errorMessage = errorData;
            } else if (errorData.detail) {
              errorMessage = errorData.detail;
            } else if (errorData.non_field_errors) {
              errorMessage = errorData.non_field_errors.join("، ");
            } else if (typeof errorData === "object") {
              if (errorData.email) {
                errorMessage = `ایمیل: ${errorData.email.join("، ")}`;
              } else if (errorData.username) {
                errorMessage = `نام کاربری: ${errorData.username.join("، ")}`;
              } else if (errorData.password) {
                errorMessage = `رمز عبور: ${errorData.password.join("، ")}`;
              } else if (errorData.password_confirm) {
                errorMessage = `تکرار رمز عبور: ${errorData.password_confirm.join("، ")}`;
              } else if (errorData.first_name) {
                errorMessage = `نام: ${errorData.first_name.join("، ")}`;
              } else if (errorData.last_name) {
                errorMessage = `نام خانوادگی: ${errorData.last_name.join("، ")}`;
              } else {
                errorMessage = Object.entries(errorData)
                  .map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join("، ") : value}`)
                  .join("؛ ");
              }
            }
          }
          ElMessage.error(errorMessage);
        } else {
          ElMessage.success("کارمند با موفقیت ثبت شد");
          
          // Emit the new member data
          emit('memberAdded', {
            id: response.data.value?.id || Date.now(), // Use API-provided ID if available
            first_name: form.value.first_name,
            last_name: form.value.last_name,
            email: form.value.email,
          });

          // Reset form
          form.value = {
            username: "",
            email: "",
            password: "",
            password_confirm: "",
            first_name: "",
            last_name: "",
          };
          formRef.value.resetFields();
        }
      } catch (error) {
        console.error("Unexpected error:", error);
        ElMessage.error("خطای ناگهانی در ثبت کارمند");
      } finally {
        loading.value = false;
      }
    } else {
      ElMessage.error("لطفاً تمام فیلدها را به درستی پر کنید");
    }
  });
};
</script>

<style scoped>
.el-form-item__label {
  @apply text-right !important;
}

.el-input {
  @apply w-full;
}

.el-button {
  @apply rounded-lg;
}

/* Manage text overflow */
.text-right {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>