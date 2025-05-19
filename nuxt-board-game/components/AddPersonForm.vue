<template>
  <div class="flex flex-col md:flex-row p-6 gap-10 w-full h-full">
    <!-- Current Members List -->
    <div class="bg-white p-12 shadow space-y-4 w-1/3 rounded-[40px]">
      <h2 class="text-lg font-semibold mb-4">اعضای کافه</h2>

      <div v-if="members && members.length > 0" class="space-y-4 overflow-scroll max-h-[500px]">
        <div
          v-for="(member, index) in members"
          :key="index"
          class="flex items-center justify-between p-2 border-b border-gray-200"
        >
          <div class="flex items-center space-x-3 space-x-reverse overflow-hidden">
            <el-avatar :size="40" src="/images/default-avatar.png" class="!bg-primary" />
            <div class="text-right overflow-hidden">
              <p class="text-sm font-medium truncate text-left ml-3">
                {{ member.first_name }} {{ member.last_name }}
              </p>
              <p class="text-xs text-gray-500 truncate text-left ml-3">
                {{ member.email }}
              </p>
            </div>
          </div>
          <el-icon class="cursor-pointer text-gray-400 hover:text-gray-600">
            <Edit />
          </el-icon>
        </div>
      </div>
      <p v-else class="text-center text-gray-500">هیچ عضوی یافت نشد</p>
    </div>

    <!-- Add User Form -->
    <div class="bg-white shadow space-y-4 w-1/3 p-12 rounded-[40px] h-full">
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
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { ElMessage } from "element-plus";
import { User, Message, Lock, Edit } from "@element-plus/icons-vue";
import { useRuntimeConfig } from "#imports";
import { useAuth } from "~/composables/useAuth";
import type { NewEmployeeRequest } from "~/types/api";
// Form and form reference for validation
const { accessToken } = useAuth();

const config = useRuntimeConfig();
const apiBase = config.public.apiBase;
const formRef = ref(null);

// تعریف متغیر تایپ‌شده برای فرم
const form = ref<NewEmployeeRequest>({
  username: "",
  email: "",
  password: "",
  password_confirm: "",
  first_name: "",
  last_name: "",
});
const loading = ref(false);


// Validation rules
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

// List of current members
const members = ref([]);

// Fetch members from API (فعلاً غیرفعال چون API آماده نیست)
const { data: membersData, error: fetchError, pending: fetchPending } = await useFetch(
  `${apiBase}employees/`,
  {
    method: "GET",
    headers: { "Content-Type": "application/json" },
  }
);

onMounted(() => {
  // اگر API آماده بود، این بخش رو فعال کنید
  // if (fetchError.value) {
  //   ElMessage.error("خطا در بارگذاری لیست کارمندان: " + fetchError.value.message);
  //   console.error("Fetch error:", fetchError.value);
  // } else {
  //   members.value = membersData.value || [];
  // }
  // داده‌های تستی موقت
  members.value = [
    { id: 1, first_name: "علی", last_name: "رحیمی", email: "ali@example.com" },
    { id: 2, first_name: "سارا", last_name: "کریمی", email: "sara@example.com" },
  ];
});

// Form submission to API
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
          throw response.error.value;
        }
        ElMessage.success("کارمند با موفقیت ثبت شد");
        form.value = {
          username: "",
          email: "",
          password: "",
          password_confirm: "",
          first_name: "",
          last_name: "",
        };
        formRef.value.resetFields();
        // به‌روزرسانی لیست کارمندان (فعلاً غیرفعال چون API GET آماده نیست)
        // const { data: newMembersData } = await useFetch(`${apiBase}employees/`, {
        //   method: "GET",
        //   headers: { "Content-Type": "application/json" },
        // });
        // members.value = newMembersData.value || [];
        // اضافه کردن عضو جدید به لیست تستی
        members.value.push({
          id: members.value.length + 1,
          first_name: form.value.first_name,
          last_name: form.value.last_name,
          email: form.value.email,
        });
      } catch (error) {
        console.log("Submit error:", error);
        let errorMessage = "خطا در ثبت کارمند";
        if (error.data?.value) {
          const errors = error.data.value;
          if (errors.email) errorMessage = `ایمیل: ${errors.email[0]}`;
          else if (errors.username) errorMessage = `نام کاربری: ${errors.username[0]}`;
          else if (errors.password) errorMessage = `رمز عبور: ${errors.password[0]}`;
          else if (errors.password_confirm)
            errorMessage = `تکرار رمز عبور: ${errors.password_confirm[0]}`;
          else if (errors.detail) errorMessage = errors.detail;
          else if (errors.non_field_errors) errorMessage = errors.non_field_errors[0];
        } else {
          errorMessage = error.message || "خطا ناشناخته";
        }
        ElMessage.error(errorMessage);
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

/* Scrollbar styling */
.overflow-scroll {
  scrollbar-width: thin;
  scrollbar-color: #d1d5db #f3f4f6;
}
.overflow-scroll::-webkit-scrollbar {
  width: 8px;
}
.overflow-scroll::-webkit-scrollbar-track {
  background: #f3f4f6;
}
.overflow-scroll::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 4px;
}
</style>