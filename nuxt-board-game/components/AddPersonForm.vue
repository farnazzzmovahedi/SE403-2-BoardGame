<template>
  <div class="flex flex-col md:flex-row p-6 gap-10 w-full h-full">
    <!-- Current Members List -->
    <div class="bg-white p-12 shadow space-y-4 w-1/3 rounded-[40px]">
      <h2 class="text-lg font-semibold mb-4">اعضای کافه</h2>
      <div v-if="members.length" class="space-y-4 overflow-scroll">
        <div
          v-for="(member, index) in members"
          :key="index"
          class="flex items-center justify-between p-2 border-b border-gray-200"
        >
          <div
            class="flex items-center space-x-3 space-x-reverse overflow-hidden"
          >
            <el-avatar
              :size="40"
              src="/images/default-avatar.png"
              class="!bg-primary"
            />
            <div class="text-right overflow-hidden">
              <p class="text-sm font-medium truncate text-left ml-3">
                {{ member.name }}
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
      <h2 class="text-lg font-semibold mb-4">افزودن کاربر جدید</h2>
      <el-form
        :model="form"
        label-position="top"
        :rules="rules"
        ref="formRef"
        autocomplete="off"
      >
        <el-form-item label="نام و نام خانوادگی" prop="name">
          <el-input
            v-model="form.name"
            placeholder="نام و نام خانوادگی"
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

        <el-form-item label="تکرار رمز عبور" prop="confirmPassword">
          <el-input
            v-model="form.confirmPassword"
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
            class="w-full !h-12 !bg-primary hover:!bg-primary-shade-1 hover:!border-primary-shade-1 transition duration-500 ease-in-out"
          >
            ذخیره
          </el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { User, Message, Lock, Edit } from "@element-plus/icons-vue";

// Form and form reference for validation
const formRef = ref(null);
const form = ref({
  name: "",
  email: "",
  password: "",
  confirmPassword: "",
});

// Validation rules
const rules = ref({
  name: [
    {
      required: true,
      message: "لطفاً نام و نام خانوادگی را وارد کنید",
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
  confirmPassword: [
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
});

// List of current members (sample data)
const members = ref([
  {
    name: "علی رحیمی",
    email: "کارمند کافه",
    avatar: "/images/avatar1.png",
  },
  {
    name: "محمد احمدی",
    email: "کارمند کافه",
    avatar: "/images/avatar2.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
  {
    name: "حسن کریمی",
    email: "کارمند کافه",
    avatar: "/images/avatar3.png",
  },
]);

// Form submission method
const submitForm = () => {
  formRef.value.validate((valid) => {
    if (valid) {
      console.log("Form submitted:", form.value);
      members.value.push({
        name: form.value.name,
        email: form.value.email,
        avatar: "/images/default-avatar.png",
      });
      ElMessage.success("کاربر با موفقیتdodded");
      form.value = { name: "", email: "", password: "", confirmPassword: "" }; // Reset form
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
