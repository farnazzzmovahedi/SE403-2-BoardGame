<template>
  <div
    class="login-form-container max-w-md mx-auto p-7 bg-white shadow-lg rounded-[30px]"
  >
    <!-- User avatar -->
    <div class="avatar-wrapper flex justify-center mb-5">
      <el-avatar
        :size="150"
        src="/images/default-avatar.png"
        class="!bg-primary"
      />
    </div>

    <!-- Login form -->
    <el-form
      ref="loginFormRef"
      :model="loginForm"
      :rules="rules"
      class="login-form w-full"
      label-position="top"
    >
      <!-- First name field -->
      <el-form-item label="نام" prop="firstName">
        <el-input
          v-model="loginForm.firstName"
          placeholder="نام خود را وارد کنید"
          clearable
          autocomplete="off"
        />
      </el-form-item>

      <!-- Last name field -->
      <el-form-item label="نام خانوادگی" prop="lastName">
        <el-input
          v-model="loginForm.lastName"
          placeholder="نام خانوادگی خود را وارد کنید"
          clearable
          autocomplete="off"
        />
      </el-form-item>

      <!-- Email field -->
      <el-form-item label="ایمیل" prop="email">
        <el-input
          v-model="loginForm.email"
          placeholder="ایمیل خود را وارد کنید"
          type="email"
          clearable
          autocomplete="off"
        />
      </el-form-item>

      <!-- Password field -->
      <el-form-item label="رمز عبور" prop="password">
        <el-input
          v-model="loginForm.password"
          placeholder="رمز عبور خود را وارد کنید"
          type="password"
          show-password
          clearable
          autocomplete="off"
        />
      </el-form-item>

      <!-- Buttons -->
      <div class="buttons-wrapper flex flex-col gap-3 !mt-6">
        <el-button
          type="primary"
          class="login-btn w-full rounded-lg text-base font-bold !m-0 !py-4  !bg-primary hover:!bg-primary-shade-1 hover:!border-primary-shade-1 transition duration-500 ease-in-out"
          @click="submitForm"
        >
          ذخیره
        </el-button>
        
        <el-button
          type="danger"
          class="cancel-btn w-full rounded-sm text-base font-bold !m-0 !py-4 !border-red-600 !text-red-600 !bg-transparent hover:!bg-red-600 hover:!text-white transition duration-500 ease-in-out"
          @click="deleteEmployee"
        >
          حذف
        </el-button>
      </div>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive, watch } from "vue";
import { ElMessage } from "element-plus";
import { useRuntimeConfig } from "#imports";
import { useAuth } from "~/composables/useAuth";
import { useFetch } from "#app";

const emit = defineEmits(['close', 'deleted']);

const props = defineProps({
  memberData: {
    type: Object,
    default: () => ({
      first_name: "",
      last_name: "",
      email: "",
    })
  }
});

const { accessToken } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

// Define form and data
const loginFormRef = ref(null);
const loginForm = reactive({
  firstName: "",
  lastName: "",
  email: "",
  password: "",
});

// Watch for changes in memberData
watch(() => props.memberData, (newVal) => {
  if (newVal) {
    loginForm.firstName = newVal.first_name;
    loginForm.lastName = newVal.last_name;
    loginForm.email = newVal.email;
  }
}, { immediate: true });

// Form validation rules
const rules = {
  firstName: [
    {
      required: true,
      message: "لطفاً نام خود را وارد کنید",
      trigger: "blur",
    },
  ],
  lastName: [
    { required: true, message: "لطفاً نام خانوادگی خود را وارد کنید", trigger: "blur" },
  ],
  email: [
    { required: true, message: "لطفاً ایمیل خود را وارد کنید", trigger: "blur" },
    { type: "email", message: "لطفاً یک ایمیل معتبر وارد کنید", trigger: "blur" },
  ],
  password: [
    { required: true, message: "لطفاً رمز عبور خود را وارد کنید", trigger: "blur" },
    {
      min: 6,
      message: "رمز عبور باید حداقل 6 کاراکتر باشد",
      trigger: "blur",
    },
  ],
};

// Function to submit form
const submitForm = () => {
  loginFormRef.value.validate((valid) => {
    if (valid) {
      console.log("Form submitted successfully:", loginForm);
      // Here you can implement update logic
      emit('close');
    } else {
      console.log("Error in form validation");
    }
  });
};

// Function to delete employee
const deleteEmployee = async () => {
  const token = accessToken.value || localStorage.getItem("accessToken");
  if (!props.memberData.id) {
    ElMessage.error("شناسه عضو نامعتبر است");
    return;
  }
  try {
    const { error } = await useFetch(`${apiBase}employees/${props.memberData.id}/`, {
      method: "DELETE",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
    });
    if (error.value) {
      throw error.value;
    }
    ElMessage.success("عضو با موفقیت حذف شد");
    emit('deleted', props.memberData.id);
    emit('close');
  } catch (err) {
    ElMessage.error("خطا در حذف عضو");
  }
};
</script>

<style>
.el-dialog {
  background: none !important;
  box-shadow: none !important;
}
</style>
