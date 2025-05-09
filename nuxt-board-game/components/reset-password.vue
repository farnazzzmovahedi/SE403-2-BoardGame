<template>
  <div class="flex items-center flex-col w-3/12 m-auto justify-center">
  <div class = "absolute top-12 right-12">
      <button
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center pl-1"
        @click="GoToVerifyCode"
      >
        <Icon name="material-symbols:arrow-back-ios-new-rounded" size="30" />
      </button>
      </div>
    <div class="flex flex-col items-center">
      <div>
        <img src="@/assets/images/logo.png" class="w-32 fill-primary" />
      </div>
      <div class="flex flex-col items-center justify-center gap-4 mb-10">
        <div class="font-semibold text-2xl text-[#000000C2]">تغییر رمز عبور</div>
        <div class="font-light text-grayText">رمز عبور جدید خود را وارد کنید</div>
      </div>
    </div>

    <div class="w-full">
      <el-form
        :model="loginForm"
        ref="loginFormRef"
        label-width="80px"
        label-position="top"
        class="w-full space-y-4"
      >
        <el-form-item
          label="رمز عبور"
          prop="password"
          :rules="[
            { required: true, message: 'رمز عبور را وارد کنید', trigger: 'blur' },
            { min: 6, message: 'رمز باید حداقل ۶ کاراکتر باشد', trigger: 'blur' }
          ]"
        >
          <el-input
            class="w-full h-10 !bg-ghostWhite"
            :style="{ '--el-input-border-radius': '0.7rem' }"
            v-model="loginForm.password"
            type="password"
            show-password
            dir="ltr"
          />
        </el-form-item>

        <el-form-item
          label="تکرار رمز عبور"
          prop="confirmPassword"
          :rules="[
            { required: true, message: 'تکرار رمز عبور را وارد کنید', trigger: 'blur' },
            { validator: validateConfirmPassword, trigger: 'blur' }
          ]"
        >
          <el-input
            class="w-full h-10 !bg-ghostWhite"
            :style="{ '--el-input-border-radius': '0.7rem' }"
            v-model="loginForm.confirmPassword"
            dir="ltr"
            type="password"
            show-password
          />
        </el-form-item>

        <el-form-item>
          <button
            class="w-full h-10 bg-primary text-white rounded-xl hover:bg-primary-dark transition"
            @click="submitForm"
            type="button"
          >
            تایید
          </button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

const emit = defineEmits(['navigate']);
const loginFormRef = ref(null)

const loginForm = reactive({
  password: '',
  confirmPassword: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== loginForm.password) {
    callback(new Error('رمز عبور و تکرار آن یکسان نیستند'))
  } else {
    callback()
  }
}
const GoToVerifyCode = () => {
  emit('navigate', 'VerifyCode');
};

const submitForm = () => {
  loginFormRef.value.validate((valid) => {
    if (valid) {
      // Submit logic here
      ElMessage.success('رمز با موفقیت تغییر کرد');
      emit('navigate', 'LoginForm');
    }
  })
}
</script>
