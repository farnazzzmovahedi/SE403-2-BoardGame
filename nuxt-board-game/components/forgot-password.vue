<template>
    <div class="flex items-center flex-col w-3/12 m-auto justify-center">
      <div class = "absolute top-12 right-12">
      <button
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center pl-1"
        @click="GoToLogin"
      >
        <Icon name="material-symbols:arrow-back-ios-new-rounded" size="30" />
      </button>
      </div>
      <div class="flex items-center flex-col">
      <div>
        <img src="@/assets/images/logo.png" class="w-32 fill-primary" />
        </div>
        <div class = "flex flex-col items-center justify-center gap-4 mb-10">
        <div class="font-semibold text-2xl text[#000000C2]">بازیابی رمز بوردینو</div>
        <div class="font-light text-grayText">ایمیل خود را وارد کنید</div>
        </div> 
      </div> 
      <div class="w-full">
      <el-form :model="form"
       ref="formRef"
        label-position="top"
         class="w-full">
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
            dir="ltr"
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

const emit = defineEmits(['navigate']);
const GoToLogin = () => {
  emit('navigate', 'LoginForm');
};

const handleSubmit = () => {
  formRef.value.validate((valid) => {
    if (!valid) return;
    // Simulate API call here
    
    ElMessage.success('کد بازیابی ارسال شد');
    emit('navigate', 'VerifyCode');
  });
};
</script>

<style>
.el-form-item__content {
  flex-direction: row-reverse !important;
}
</style>
