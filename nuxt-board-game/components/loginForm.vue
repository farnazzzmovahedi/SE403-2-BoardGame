<template>
  <div class="flex items-center flex-col w-3/12 m-auto justify-center ">
    <div class="flex items-center flex-col">

        <div>
        <img
            src="@/assets/images/logo.png"
            class="w-32 fill-primary"
        ></img>
        </div>
                <div class="flex flex-col items-center justify-center gap-4 mb-10">
                    <div class="font-semibold text-2xl text[#000000C2]">به بوردینو خوش آمدید</div>
                    <div class="font-light text[#0000008A]">ایمیل و رمز خود را وارد کنید</div>
                </div>
    </div>

    <!-- <div class="flex mb-4 bg-primary p-1 rounded-2xl w-10/12 items-center justify-center mt-10">
      <button 
        v-for="tab in tabs" 
        :key="tab" 
        @click="activeTab = tab" 
        class="p-2 text-center rounded-2xl transition-colors size-max w-full items-center flex justify-center"
        :class="activeTab === tab ? 'bg-white text-black ' : 'bg-transparent text-gray-700'">
        {{ tab }}
      </button>
    </div> -->
    <div class="w-full">
      <el-form v-if="activeTab === 'کارکنان'" :model="loginForm" ref="loginFormRef" label-width="80px" label-position="top" class="w-full">
      <el-form-item label="ایمیل" prop="email" :rules="[{ required: true, message: 'ایمیل را وارد کنید', trigger: 'blur' }]">
        <el-input class="w-full h-10" :style="{ '--el-input-border-radius': '0.7rem' }" v-model="loginForm.email" type="email"  />
      </el-form-item>
      
      <el-form-item label="رمز عبور" prop="password" :rules="[{ required: true, message: 'رمز عبور را وارد کنید', trigger: 'blur' }]">
        <el-input class="w-full h-10 !bg-ghostWhite" :style="{ '--el-input-border-radius': '0.7rem' }" v-model="loginForm.password" type="password"  show-password />
      </el-form-item>
      

      <el-form-item class="!ltr">
  <div class="text-left">رمز را 
    <span class="text-primary">
      <Nuxt-link to="/forgot-password">فراموش</Nuxt-link>
    </span> کردم!
  </div>
</el-form-item>

      
      <el-form-item>
        <el-button size="large" class="w-full !rounded-xl !h-10 "  type="primary" @click="handleLogin">ورود</el-button>
      </el-form-item>
    </el-form>
    
    <el-form v-else>
      <!-- فرم ثبت‌نام اینجا خواهد بود -->
      صاحب کافه
    </el-form>

    </div>
  </div>
</template> 

<script setup>
import { ref } from 'vue';

const tabs = ['کارکنان', 'صاحب کافه'];
const activeTab = ref('کارکنان');
const loginForm = ref({
  email: '',
  password: ''
});
const loginFormRef = ref(null);

const handleLogin = () => {
  loginFormRef.value.validate((valid) => {
    if (valid) {
      console.log('ورود موفق!');
      // اینجا می‌توان درخواست API ارسال کرد
    } else {
      console.log('خطا در ورود!');
    }
  });
};
</script>

<style scoped></style>
