<template>
  <el-dialog
    v-model="visible"
    title="تغییر رمز عبور"
    width="30%"
    class="rtl"
    :close-on-click-modal="false"
  >
    <el-form :model="passwordForm" label-position="top">
      <el-form-item label="رمز فعلی">
        <el-input
          v-model="passwordForm.old_password"
          type="password"
          placeholder="رمز فعلی خود را وارد کنید"
        />
      </el-form-item>
      <el-form-item label="رمز جدید">
        <el-input
          v-model="passwordForm.new_password"
          type="password"
          placeholder="رمز جدید را وارد کنید"
        />
      </el-form-item>
      <el-form-item label="تایید رمز جدید">
        <el-input
          v-model="passwordForm.confirm_new_password"
          type="password"
          placeholder="رمز جدید را مجدداً وارد کنید"
        />
      </el-form-item>
    </el-form>
    <template #footer>
      <div class="flex justify-between w-full">
        <el-button @click="closeModal">بستن</el-button>
        <el-button type="primary" @click="changePassword">ذخیره</el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, watch } from "vue";
import { ElMessage } from "element-plus";
import { useRuntimeConfig } from "#imports";

const props = defineProps({
  modelValue: {
    type: Boolean,
    required: true
  }
});

const emit = defineEmits(['update:modelValue', 'password-changed']);

const visible = ref(props.modelValue);

watch(() => props.modelValue, (newVal) => {
  visible.value = newVal;
});

watch(() => visible.value, (newVal) => {
  emit('update:modelValue', newVal);
});

const passwordForm = ref({
  old_password: "",
  new_password: "",
  confirm_new_password: ""
});

const closeModal = () => {
  visible.value = false;
  resetForm();
};

const resetForm = () => {
  passwordForm.value = {
    old_password: "",
    new_password: "",
    confirm_new_password: ""
  };
};

const changePassword = async () => {
  try {
    // Log form values for debugging
    console.log("Form values before validation:", passwordForm.value);

    // Validation
    if (!passwordForm.value.old_password) {
      ElMessage.error("لطفاً رمز فعلی را وارد کنید");
      return;
    }
    
    if (!passwordForm.value.new_password) {
      ElMessage.error("لطفاً رمز جدید را وارد کنید");
      return;
    }
    
    if (!passwordForm.value.confirm_new_password) {
      ElMessage.error("لطفاً تأیید رمز جدید را وارد کنید");
      return;
    }
    
    if (passwordForm.value.new_password !== passwordForm.value.confirm_new_password) {
      ElMessage.error("رمز جدید و تأیید رمز جدید مطابقت ندارند");
      return;
    }

    const token = localStorage.getItem("accessToken");
    if (!token) {
      console.error("توکن یافت نشد");
      ElMessage.error("لطفاً دوباره وارد سیستم شوید");
      return;
    }

    const config = useRuntimeConfig();
    const apiBase = config.public.apiBase;

    const passwordData = {
      old_password: passwordForm.value.old_password.trim(),
      new_password: passwordForm.value.new_password.trim(),
      confirm_new_password: passwordForm.value.confirm_new_password.trim()
    };

    // Log request body for debugging
    console.log("Request body:", passwordData);

    const { data, error } = await useFetch(`${apiBase}me/change-password/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify(passwordData)
    });

    if (error.value) {
      const errorMessage = error.value.data?.detail || 
                          error.value.data?.old_password?.[0] || 
                          error.value.data?.confirm_new_password?.[0] || 
                          error.value.message || 
                          "خطا در تغییر رمز عبور";
      ElMessage.error(errorMessage);
      console.error("Backend error:", error.value.data);
    } else {
      ElMessage.success("رمز عبور با موفقیت تغییر یافت");
      closeModal();
      emit('password-changed');
    }
  } catch (err) {
    console.error("خطای ناگهانی:", err);
    ElMessage.error("خطای ناگهانی در تغییر رمز عبور");
  }
};
</script>

<style scoped>
.rtl {
  direction: rtl;
}
</style>