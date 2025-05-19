<template>
  <div
    class="login-form-container max-w-md mx-auto p-5 bg-white shadow-lg rounded-[40px]"
  >
    <!-- User avatar -->
    <div class="avatar-wrapper flex justify-center mb-5">
      <el-avatar
        :size="100"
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
      <div class="buttons-wrapper flex flex-col gap-3">
        <el-button
          type="primary"
          class="login-btn w-full rounded-lg text-base font-bold bg-[#2bafa0] border-[#2bafa0] !m-0"
          @click="submitForm"
        >
          ذخیره
        </el-button>
        
        <el-button
          type="danger"
          class="cancel-btn w-full rounded-lg text-base font-bold bg-wa border-[#ff4d4f] !m-0"
          @click="cancelForm"
          
        >
          حذف
        </el-button>
      </div>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive } from "vue";

// Define form and data
const loginFormRef = ref(null);
const loginForm = reactive({
  firstName: "سعید",
  lastName: "عزیزی",
  email: "ali.bokaei@gmail.com",
  password: "12345",
});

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
      // Here you can implement login logic (e.g., sending request to server)
    } else {
      console.log("Error in form validation");
    }
  });
};

// Function to cancel
const cancelForm = () => {
  loginFormRef.value.resetFields();
  console.log("Form canceled");
};
</script>
