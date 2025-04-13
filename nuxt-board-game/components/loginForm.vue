<template>
  <div class="flex items-center flex-col w-3/12 m-auto justify-center">
    <div class="flex items-center flex-col">
      <div>
        <img src="@/assets/images/logo.png" class="w-32 fill-primary" />
      </div>

      <div class="flex flex-col items-center justify-center gap-4 mb-10">
        <div class="font-semibold text-2xl text[#000000C2]">به بوردینو خوش آمدید</div>
        <div class="font-light text[#0000008A]">ایمیل و رمز خود را وارد کنید</div>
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
          :rules="[{ required: true, message: 'ایمیل را وارد کنید', trigger: 'blur' }]"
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
          :rules="[{ required: true, message: 'رمز عبور را وارد کنید', trigger: 'blur' }]"
        >
          <el-input
            class="w-full h-10 !bg-ghostWhite"
            :style="{ '--el-input-border-radius': '0.7rem' }"
            v-model="loginForm.password"
            type="password"
            show-password
          />
        </el-form-item>

        <el-form-item class="!ltr">
          <div class="text-left">
            رمز را
            <span class="text-primary">
              <Nuxt-link to="/forgot-password">فراموش</Nuxt-link>
            </span>
            کردم!
          </div>
        </el-form-item>

        <el-form-item>
          <el-button size="large" class="w-full !rounded-xl !h-10" type="primary" @click="handleLogin">ورود</el-button>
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
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

const config = useRuntimeConfig()

const tabs = ['کارکنان', 'صاحب کافه']
const activeTab = ref('کارکنان')
const loginForm = ref({
  username: '',
  password: ''
})
const loginFormRef = ref(null)

const handleLogin = async () => {
  loginFormRef.value.validate(async (valid) => {
    if (!valid) return

    try {
      const { data, error } = await useFetch(`${config.public.apiBase}token/`, {
        method: 'POST',
        body: loginForm.value
      })

      if (error.value) {
        ElMessage.error(error.value?.data?.detail || 'ورود ناموفق بود')
        return
      }

      // فرض: بک‌اندت JWT token می‌ده
      const token = data.value?.access
      if (token) {
        localStorage.setItem('token', token)
        ElMessage.success('ورود موفقیت‌آمیز بود')
        navigateTo('/dashboard')
      } else {
        ElMessage.error('توکن دریافت نشد!')
      }

    } catch (err) {
      ElMessage.error('مشکلی در ارتباط با سرور پیش آمد')
    }
  })
}
</script>
