<template>
  <div class="flex items-center flex-col w-3/12 m-auto justify-center">
    <div class="flex items-center flex-col">
      <div>
        <img src="@/assets/images/logo.png" class="w-32 fill-primary" />
      </div>

      <div class="flex flex-col items-center justify-center gap-4 mb-10">
        <div class="font-semibold text-2xl text[#000000C2]">
          به بوردینو خوش آمدید
        </div>
        <div class="font-light text-grayText">نام کاربری و رمز خود را وارد کنید</div>
      </div>
    </div>

    <div class="w-full">
      <form @submit.prevent="handleLogin">
        <el-form
          :model="loginForm"
          ref="loginFormRef"
          label-width="80px"
          label-position="top"
          class="w-full"
        >
          <el-form-item
            label="نام کاربری"
            prop="username"
            :rules="[
              { required: true, message: 'نام کاربری را وارد کنید', trigger: 'blur' },
            ]"
          >
            <el-input
              class="w-full h-10"
              :style="{ '--el-input-border-radius': '0.7rem', 'text-align': 'left' }"
              v-model="loginForm.username"
              type="string"
              dir="ltr"
              @keydown.enter="focusPassword"
              ref="usernameInput"
            />
          </el-form-item>

          <el-form-item
            label="رمز عبور"
            prop="password"
            :rules="[
              {
                required: true,
                message: 'رمز عبور را وارد کنید',
                trigger: 'blur',
              },
            ]"
          >
            <el-input
              class="w-full h-10"
              :style="{ '--el-input-border-radius': '0.7rem', 'text-align': 'left' }"
              v-model="loginForm.password"
              type="password"
              show-password
              dir="ltr"
              @keydown.enter="handleLogin"
              ref="passwordInput"
            />
          </el-form-item>

          <el-form-item class="-mt-2">
            <div class="text-left">
              رمز را
              <span class="text-primary cursor-pointer">
                <button type="button" @click="goToForgotPassword">فراموش</button>
              </span>
              کردم!
            </div>
          </el-form-item>

          <el-form-item>
            <el-button
              @click="handleLogin"
              type="submit"
              class="w-full !rounded-xl !h-10 !bg-primary !text-white hover:bg-primary-dark transition duration-300"
            >
              ورود
            </el-button>
          </el-form-item>
        </el-form>
      </form>
    </div>
  </div>
</template>

<script setup>

const emit = defineEmits(['navigate']);

const goToForgotPassword = () => {
  emit('navigate', 'ForgotPassword');
};

import { ref } from "vue";
import { ElMessage } from "element-plus";

const config = useRuntimeConfig();

const loginForm = ref({
  username: "",
  password: "",
});
const loginFormRef = ref(null);
const usernameInput = ref(null);
const passwordInput = ref(null);

const { login } = useAuth();

const handleLogin = async () => {
  loginFormRef.value.validate(async (valid) => {
    if (!valid) return;
    try {
      await login(loginForm.value.username, loginForm.value.password);
      ElMessage.success("ورود موفق بود");
    } catch (err) {
      ElMessage.error("اطلاعات ورود اشتباه است");
    }
  });
};

const focusPassword = () => {
  passwordInput.value?.focus();
};
</script>

<style>
.el-form-item__content {
  flex-direction: row-reverse !important;
}

</style>
