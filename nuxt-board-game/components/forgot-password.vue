<xaiArtifact artifact_id="eb867317-6914-4893-a48b-64beebc26708" artifact_version_id="eadd2a2e-01c6-481f-8a46-a5d8be431018" title="forgot-password.vue" contentType="text/vue"/>
<template>
  <div class="flex items-center flex-col w-3/12 m-auto justify-center">
    <div class="absolute top-12 right-12">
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
      <div class="flex flex-col items-center justify-center gap-4 mb-10">
        <div class="font-semibold text-2xl text[#000000C2]">بازیابی رمز بوردینو</div>
        <div class="font-light text-grayText">ایمیل خود را وارد کنید</div>
      </div>
    </div>
    <div class="w-full">
      <el-form
        :model="form"
        ref="formRef"
        label-position="top"
        class="w-full"
        @submit.prevent="handleSubmit"
      >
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
            type="email"
            autocomplete="email"
            name="email"
          />
        </el-form-item>

        <el-button
          @click="handleSubmit"
          :loading="isLoading"
          class="w-full mt-4 !rounded-xl !h-10 !bg-primary !text-white hover:bg-primary-dark transition duration-300"
        >
          ارسال کد بازیابی
        </el-button>
      </el-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, getCurrentInstance } from 'vue';
import type { FormInstance } from 'element-plus';

// Form state
const form = ref({ email: '' });
const formRef = ref<FormInstance | null>(null);

// Use composable
const { isLoading, sendResetCode } = usePasswordReset();

// Navigation
const emit = defineEmits<{
  (e: 'navigate', component: string): void;
}>();

const GoToLogin = () => {
  emit('navigate', 'LoginForm');
};

// Get parent instance to call updateResetData
const instance = getCurrentInstance();
const parent = instance?.parent?.exposed as { updateResetData?: (token: string, email: string) => void };

// Submit handler
const handleSubmit = async () => {
  if (!formRef.value) return;

  formRef.value.validate(async (valid: boolean) => {
    if (!valid) return;

    const normalizedEmail = form.value.email.toLowerCase().trim();
    const token = await sendResetCode(normalizedEmail);
    if (token) {
      ElMessage.success('ایمیل بازیابی با موفقیت ارسال شد');
      setTimeout(() => {
        emit('navigate', 'LoginForm');
      }, 1000);
    }
  });
};

</script>

<style>
.el-form-item__content {
  flex-direction: row-reverse !important;
}
</style>