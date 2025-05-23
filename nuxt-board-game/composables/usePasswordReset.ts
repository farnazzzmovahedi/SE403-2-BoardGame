import { ref } from "vue";
import { useFetch } from "#app";
import { ElMessage } from "element-plus";
import { useRuntimeConfig } from "#imports";

export const usePasswordReset = () => {
  const isLoading = ref(false);
  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase; // Matches your setup
  const isResetModalOpen = useState("is-reset-modal-open", () => false); // optional UI control

  const sendResetCode = async (email: string): Promise<boolean> => {
    isLoading.value = true;

    try {
      const trimmedEmail = email.trim();

      const { data, error } = await useFetch(`${apiBase}password-reset/`, {
        method: "POST",
        body: {
          email: trimmedEmail,
        },
      });

      if (error.value) {
        if (error.value.statusCode === 404) {
          ElMessage.error("کاربری با این ایمیل یافت نشد");
        } else if (error.value.statusCode === 400) {
          ElMessage.error("ایمیل نامعتبر است");
        } else {
          ElMessage.error("خطایی در ارسال ایمیل رخ داد");
        }
        return false;
      }
      return true;
    } catch (err) {
      console.error("خطا در ارسال کد بازیابی:", err);
      ElMessage.error("مشکلی در ارتباط با سرور رخ داد");
      return false;
    } finally {
      isLoading.value = false;
    }
  };

  return {
    isLoading,
    sendResetCode,
    isResetModalOpen,
  };
};
