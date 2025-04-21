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
        <div class="font-light text-grayText">ایمیل و رمز خود را وارد کنید</div>
      </div>
    </div>

    <div class="w-full">
      <el-form
        v-if="activeTab === 'کارکنان'"
        :model="loginForm"
        ref="loginFormRef"
        label-width="80px"
        label-position="top"
        class="w-full"
      >
        <el-form-item
          label="ایمیل"
          prop="username"
          :rules="[
            { required: true, message: 'ایمیل را وارد کنید', trigger: 'blur' },
          ]"
        >
          <el-input
            class="w-full h-10"
            :style="{ '--el-input-border-radius': '0.7rem' }"
            v-model="loginForm.username"
            type="string"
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
            class="w-full h-10 !bg-ghostWhite"
            :style="{ '--el-input-border-radius': '0.7rem' }"
            v-model="loginForm.password"
            type="password"
            show-password
          />
        </el-form-item>

        <el-form-item class="-mt-2">
          <div class="text-left">
            رمز را
            <span class="text-primary">
              <Nuxt-link to="/forgot-password">فراموش</Nuxt-link>
            </span>
            کردم!
          </div>
        </el-form-item>

        <el-form-item>
          <button
            @click="handleLogin"
            class="w-full rounded-xl h-10 bg-primary text-white hover:bg-primary-dark transition duration-300"
          >
            ورود
          </button>
        </el-form-item>
      </el-form>

      <el-form v-else>
        <!-- فرم ثبت‌نام -->
        صاحب کافه
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { ElMessage } from "element-plus";

const config = useRuntimeConfig();

const tabs = ["کارکنان", "صاحب کافه"];
const activeTab = ref("کارکنان");
const loginForm = ref({
  username: "",
  password: "",
});
const loginFormRef = ref(null);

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
</script>

<style>
.el-form-item__content {
  flex-direction: row-reverse !important;
}
</style>
