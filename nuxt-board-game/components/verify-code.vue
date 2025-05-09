<template>
  <div class="flex items-center flex-col w-3/12 m-auto justify-center">
  <div class = "absolute top-12 right-12">
      <button
        class="text-[#2bafa0] w-10 h-10 rounded-full bg-white flex items-center justify-center pl-1"
        @click="GoToForgetPass"
      >
        <Icon name="material-symbols:arrow-back-ios-new-rounded" size="30" />
      </button>
      </div>
    <div class="flex flex-col items-center mb-10">
      <div>
        <img src="@/assets/images/logo.png" class="w-32 fill-primary" />
      </div>
      <div class="flex flex-col items-center justify-center gap-4">
        <div class="font-semibold text-2xl text-[#000000C2]">تایید کد</div>
        <div class="font-light text-grayText">
          کدی که به ایمیل شما ارسال شده است را وارد کنید
        </div>
      </div>
    </div>

    <form @submit.prevent="handleVerify" class="w-full space-y-4">
    <div class="relative mb-4">
    <label class="absolute -top-5 text-sm font-light text-grayText">کد امنیتی</label>
    </div>
      <div class="flex gap-2 justify-center mb-4" dir="ltr">
        <el-input
          v-for="(digit, index) in codeDigits"
          :key="index"
          v-model="codeDigits[index]"
          maxlength="1"
          class="w-10 h-10 text-center text-2xl font-bold"
          @input="onInput(index)"
          @keydown.backspace.prevent="onBackspace(index, $event)"
        />
      </div>

      <button
      @click="handleVerify"
        type="submit"
        class="w-full h-10 bg-primary text-white rounded-xl hover:bg-primary-dark transition"
      >
        تایید
      </button>
    </form>

    <div class="mt-4 text-sm text-gray-500 text-center h-6">
      <template v-if="timer > 0">ارسال مجدد کد:
        <span class="text-primary font-semibold">{{ timer }} ثانیه</span>
      </template>
      <template v-else>
        کدی دریافت نکردید؟
        <span class="text-primary cursor-pointer font-medium" @click="resendCode">
          ارسال مجدد
        </span>
      </template>
    </div>
  </div>
</template>

<script setup>
const emit = defineEmits(['navigate']);

import { ref, onMounted } from "vue";
import { ElMessage } from "element-plus";

const codeDigits = ref(["", "", "", "", "", ""]);
const timer = ref(60);
let intervalId = null;

const onInput = (index) => {
  if (codeDigits.value[index].length === 1 && index < 5) {
    const next = document.querySelectorAll("input")[index + 1];
    next && next.focus();
  }
};

const onBackspace = (index, event) => {
  if (codeDigits.value[index] === "") {
    if (index > 0) {
      const prev = document.querySelectorAll("input")[index - 1];
      prev && prev.focus();
    }
  } else {
    codeDigits.value[index] = "";
  }
};

const GoToForgetPass = () => {
  emit('navigate', 'ForgotPassword');
};

const handleVerify = () => {
  const code = codeDigits.value.join("");
  if (code.length < 6) {
    ElMessage.error("کد ۶ رقمی را کامل وارد کنید");
    return;
  }
  ElMessage.success("تایید شد");
  emit('navigate', 'ResetPassword');
};

const resendCode = () => {
  ElMessage.success("کد مجدداً ارسال شد");
  codeDigits.value = ["", "", "", "", "", ""];
  startTimer();
};

const startTimer = () => {
  timer.value = 60;
  clearInterval(intervalId);
  intervalId = setInterval(() => {
    if (timer.value > 0) {
      timer.value--;
    } else {
      clearInterval(intervalId);
    }
  }, 1000);
};

onMounted(() => {
  startTimer();
});
</script>

<style scoped>
.el-input__wrapper {
  @apply w-12 h-12 rounded-lg border border-gray-300 flex items-center justify-center;
}

.el-input__inner {
  @apply text-center text-2xl font-bold !p-0;
}
</style>

