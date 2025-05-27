// composables/usePasswordResetConfirm.ts
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { useFetch, useRuntimeConfig } from "#app";

export function usePasswordResetConfirm() {
  const isLoading = ref(false);
  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;

  const confirmPasswordReset = async (
    uidb64: string,
    token: string,
    password: string,
    passwordConfirm: string
  ) => {
    isLoading.value = true;

    try {
      const { error } = await useFetch(
        `${apiBase}password-reset/${uidb64}/${token}/`,
        {
          method: "POST",
          body: {
            password,
            password_confirm: passwordConfirm,
          },
        }
      );

      if (error.value) {
        ElMessage.error("خطا در تایید رمز عبور جدید");
        console.error("Reset confirm error:", error.value);
        return false;
      }

      ElMessage.success("رمز عبور با موفقیت تغییر کرد");
      return true;
    } catch (err) {
      console.error("Unexpected error during reset confirmation:", err);
      ElMessage.error("خطای غیرمنتظره‌ای رخ داد");
      return false;
    } finally {
      isLoading.value = false;
    }
  };

  return {
    isLoading,
    confirmPasswordReset,
  };
}
