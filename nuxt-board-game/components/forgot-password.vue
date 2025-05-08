<template>
  <div class="flex items-center justify-center h-screen bg-ghostWhite">
    <div class="w-full max-w-md text-center">
      <div class="flex flex-col items-center mb-8">
        <img src="@/assets/images/logo.png" class="w-16 mb-4" />
        <h2 class="text-2xl font-semibold text-gray-800">بازیابی رمز بوردینو</h2>
        <p class="text-grayText text-sm mt-2">ایمیل خود را وارد کنید</p>
      </div>

      <el-form :model="form" ref="formRef" label-position="top" class="text-right">
        <el-form-item
          label="ایمیل"
          prop="email"
          :rules="[
            { required: true, message: 'ایمیل را وارد کنید', trigger: 'blur' },
            { type: 'email', message: 'ایمیل معتبر وارد کنید', trigger: 'blur' },
          ]"
        >
          <el-input
            v-model="form.email"
            class="w-full h-10"
            :style="{ '--el-input-border-radius': '0.7rem' }"
          />
        </el-form-item>

        <el-button
          @click="handleSubmit"
          class="w-full mt-4 !rounded-xl !h-10 !bg-primary !text-white hover:bg-primary-dark transition duration-300"
        >
          ارسال کد بازیابی
        </el-button>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { ElMessage } from 'element-plus';

const form = ref({ email: '' });
const formRef = ref(null);

const handleSubmit = () => {
  formRef.value.validate((valid) => {
    if (!valid) return;
    // Simulate API call here
    ElMessage.success('کد بازیابی ارسال شد');
  });
};
</script>

<style>
.el-form-item__content {
  flex-direction: row-reverse !important;
}
</style>
