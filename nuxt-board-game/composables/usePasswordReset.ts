interface ForgotPasswordResponse {
  token: string;
  message: string;
}

interface VerifyCodeResponse {
  message: string;
}

interface ResetPasswordResponse {
  message: string;
}

interface ApiError {
  error: string;
}

export const usePasswordReset = () => {
  const config = useRuntimeConfig();
  const apiBaseUrl = config.public.apiBaseUrl;
  const isLoading = ref(false);

  // Send reset code to email
  const sendResetCode = async (email: string): Promise<string | null> => {
    isLoading.value = true;
    try {
      const response = await $fetch<ForgotPasswordResponse>('/api/auth/forgot-password', {
        method: 'POST',
        baseURL: apiBaseUrl,
        body: { email },
      });
      ElMessage.success('کد بازیابی ارسال شد');
      return response.token;
    } catch (error: any) {
        
      const errorMessage = (error.data as ApiError).error ? 'خطایی رخ داد' :(error.data as ApiError).error ;
      ElMessage.error(errorMessage);
      return null;
    } finally {
      isLoading.value = false;
    }
  };

  // Verify the reset code
  const verifyCode = async (token: string, code: string): Promise<boolean> => {
    isLoading.value = true;
    try {
      await $fetch<VerifyCodeResponse>('/api/auth/verify-code', {
        method: 'POST',
        baseURL: apiBaseUrl,
        body: { token, code },
      });
      ElMessage.success('تایید شد');
      return true;
    } catch (error: any) {
      const errorMessage = (error.data as ApiError)?.error || 'کد نامعتبر است';
      ElMessage.error(errorMessage);
      return false;
    } finally {
      isLoading.value = false;
    }
  };

  // Reset the password
  const resetPassword = async (token: string, password: string): Promise<boolean> => {
    isLoading.value = true;
    try {
      await $fetch<ResetPasswordResponse>('/api/auth/reset-password', {
        method: 'POST',
        baseURL: apiBaseUrl,
        body: { token, password },
      });
      ElMessage.success('رمز با موفقیت تغییر کرد');
      return true;
    } catch (error: any) {
      const errorMessage = (error.data as ApiError)?.error || 'خطایی رخ داد';
      ElMessage.error(errorMessage);
      return false;
    } finally {
      isLoading.value = false;
    }
  };

  return {
    isLoading,
    sendResetCode,
    verifyCode,
    resetPassword,
  };
};