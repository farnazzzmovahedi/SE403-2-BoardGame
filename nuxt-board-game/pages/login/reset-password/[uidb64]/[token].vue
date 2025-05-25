<template>
<div class="bg-ghostWhite h-screen w-screen flex items-center justify-center">
  <div class="flex items-center flex-col w-3/12 m-auto justify-center">
    <div class="flex flex-col items-center">
      <img src="@/assets/images/logo.png" class="w-32" />
      <div class="flex flex-col items-center gap-4 mb-10">
        <div class="font-semibold text-2xl text-[#000000C2]">تغییر رمز عبور</div>
        <div class="font-light text-grayText">رمز عبور جدید خود را وارد کنید</div>
      </div>
    </div>

    <div class="w-full">
      <el-form
        :model="form"
        ref="formRef"
        label-width="80px"
        label-position="top"
        class="w-full space-y-4"
        @submit.prevent="submitForm"
      >
        <el-form-item
          label="رمز عبور"
          prop="password"
          :rules="[
            { required: true, message: 'رمز عبور را وارد کنید', trigger: 'blur' },
            { min: 8, message: 'رمز باید حداقل ۸ کاراکتر باشد', trigger: 'blur' },
            {
              validator: (rule: any, value: string, callback: (error?: Error) => void) => {
                if (/^\d+$/.test(value)) {
                  callback(new Error('رمز عبور نمی‌تواند فقط شامل اعداد باشد'));
                } else {
                  callback();
                }
              },
              trigger: 'blur'
            }
          ]"
        >
          <el-input
            class="w-full h-10 !bg-ghostWhite"
            v-model="form.password"
            type="password"
            show-password
            dir="ltr"
            :style="{ '--el-input-border-radius': '0.7rem' }"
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
            v-model="form.confirmPassword"
            type="password"
            show-password
            dir="ltr"
            :style="{ '--el-input-border-radius': '0.7rem' }"
          />
        </el-form-item>

        <el-form-item>
          <button
            class="w-full h-10 bg-primary text-white rounded-xl hover:bg-primary-dark transition"
            @click="submitForm"
            type="button"
            :disabled="isLoading"
          >
            تایید
          </button>
        </el-form-item>
      </el-form>
    </div>
  </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from "vue";
import { useRoute, useRouter } from "vue-router";
import type { FormInstance } from "element-plus";
import { usePasswordResetConfirm } from "~/composables/usePasswordResetConfirm";
import { ElMessage } from 'element-plus';

definePageMeta({
  layout: false,
});

// Access URL params from the dynamic route
const route = useRoute();
const router = useRouter();
const uidb64 = route.params.uidb64 as string;
const token = route.params.token as string;

// Form data
const form = reactive({
  password: "",
  confirmPassword: "",
});
const formRef = ref<FormInstance | null>(null);

const { isLoading, confirmPasswordReset } = usePasswordResetConfirm();

const validateConfirmPassword = (
  rule: any,
  value: string,
  callback: (error?: Error) => void
) => {
  if (value !== form.password) {
    callback(new Error("رمز عبور و تکرار آن یکسان نیستند"));
  } else {
    callback();
  }
};

const submitForm = async () => {
  if (!formRef.value) return;

  try {
    const valid = await formRef.value.validate();
    if (!valid) return;

    const success = await confirmPasswordReset(
      uidb64,
      token,
      form.password,
      form.confirmPassword
    );

    if (success) {
      router.push("/login");
    }
  } catch (error: any) {
    ElMessage({
      message: error.message || 'خطا در تغییر رمز عبور',
      type: 'error',
      duration: 3000
    });
  }
};

const goToLogin = () => {
  router.push("/login");
};
</script>
