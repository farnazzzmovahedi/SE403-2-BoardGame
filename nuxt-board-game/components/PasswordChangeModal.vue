<template>
  <el-dialog
    v-model="props.visible"
    title="تغییر رمز عبور"
    width="30%"
    class="rtl"
    :close-on-click-modal="false"
    @close="closeModal"
  >
    <el-form
      :model="passwordForm"
      label-position="top"
      :rules="rules"
      ref="formRef"
      autocomplete="off"
      class="bg-white p-4 rounded-lg"
    >
      <el-form-item label="رمز فعلی" prop="old_password">
        <el-input
          v-model="passwordForm.old_password"
          type="password"
          placeholder="رمز فعلی خود را وارد کنید"
          autocomplete="off"
        />
      </el-form-item>
      <el-form-item label="رمز جدید" prop="new_password">
        <el-input
          v-model="passwordForm.new_password"
          type="password"
          placeholder="رمز جدید را وارد کنید"
          autocomplete="off"
        />
      </el-form-item>
      <el-form-item label="تایید رمز جدید" prop="confirm_new_password">
        <el-input
          v-model="passwordForm.confirm_new_password"
          type="password"
          placeholder="رمز جدید را مجدداً وارد کنید"
          autocomplete="off"
        />
      </el-form-item>
    </el-form>
    <template #footer>
      <div class="flex justify-between w-full">
        <el-button @click="closeModal">بستن</el-button>
        <el-button type="primary" :loading="loading" @click="changePassword"
          >ذخیره</el-button
        >
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { useRuntimeConfig } from "#imports";
import { useAuth } from "~/composables/useAuth";

const emit = defineEmits<{
  (e: "update:visible", value: boolean): void;
}>();

const { accessToken } = useAuth();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;
const formRef = ref(null);
const props = defineProps<{ visible: boolean }>();
const loading = ref(false);

const passwordForm = ref({
  old_password: "",
  new_password: "",
  confirm_new_password: "",
});

const rules = ref({
  old_password: [
    { required: true, message: "لطفاً رمز فعلی را وارد کنید", trigger: "blur" },
    { min: 6, message: "رمز فعلی باید حداقل ۶ کاراکتر باشد", trigger: "blur" },
  ],
  new_password: [
    { required: true, message: "لطفاً رمز جدید را وارد کنید", trigger: "blur" },
    { min: 6, message: "رمز جدید باید حداقل ۶ کاراکتر باشد", trigger: "blur" },
  ],
  confirm_new_password: [
    {
      required: true,
      message: "لطفاً تکرار رمز جدید را وارد کنید",
      trigger: "blur",
    },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.value.new_password) {
          callback(new Error("تکرار رمز جدید با رمز جدید مطابقت ندارد"));
        } else {
          callback();
        }
      },
      trigger: "blur",
    },
  ],
});

const closeModal = () => {
  emit("update:visible", false);
  passwordForm.value = {
    old_password: "",
    new_password: "",
    confirm_new_password: "",
  };
  if (formRef.value) {
    formRef.value.resetFields();
  }
};

const changePassword = async () => {
  formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true;
      try {
        const response = await useFetch(`${apiBase}me/change-password/`, {
          method: "POST",
          body: {
            old_password: passwordForm.value.old_password,
            new_password: passwordForm.value.new_password,
            confirm_new_password: passwordForm.value.confirm_new_password,
          },
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${
              accessToken.value || localStorage.getItem("accessToken")
            }`,
          },
        });

        if (response.error.value) {
          throw response.error.value;
        }
        ElMessage.success("رمز عبور با موفقیت تغییر کرد");
        closeModal();
      } catch (error) {
        console.log("Password change error:", error);
        let errorMessage = "خطا در تغییر رمز عبور";
        if (error.data?.value) {
          const errors = error.data.value;
          if (errors.old_password)
            errorMessage = `رمز فعلی: ${errors.old_password[0]}`;
          else if (errors.new_password)
            errorMessage = `رمز جدید: ${errors.new_password[0]}`;
          else if (errors.confirm_new_password)
            errorMessage = `تکرار رمز: ${errors.confirm_new_password[0]}`;
          else if (errors.detail) errorMessage = errors.detail;
        } else {
          errorMessage = error.message || "خطا ناشناخته";
        }
        ElMessage.error(errorMessage);
      } finally {
        loading.value = false;
      }
    } else {
      ElMessage.error("لطفاً تمام فیلدها را به درستی پر کنید");
    }
  });
};
</script>

<style scoped>
.rtl {
  direction: rtl;
}

:deep(.el-dialog) {
  background-color: #ffffff !important;
  border-radius: 8px !important;
}

:deep(.el-dialog__body) {
  background-color: #ffffff !important;
}

:deep(.el-dialog__header) {
  background-color: #ffffff !important;
}

:deep(.el-dialog__footer) {
  background-color: #ffffff !important;
}

.el-form-item__label {
  @apply text-right !important;
}

.el-input {
  @apply w-full;
}

.el-button {
  @apply rounded-lg;
}

.text-right {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>