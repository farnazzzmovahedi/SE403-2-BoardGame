import { useRouter } from 'vue-router';
import { useState } from '#app';
import type { LoginResponse } from '~/types/api';

export const useAuth = () => {
  const accessToken = useState<string | null>('accessToken', () => null);
  const refreshToken = useState<string | null>('refreshToken', () => null);

  const router = useRouter();

  const login = async (email: string, password: string) => {
    try {
      const { data, error } = await useFetch<LoginResponse>('/api/token/', {
        method: 'POST',
        body: { email, password },
        watch: false,
      });

      if (error.value || !data.value) {
        throw new Error('ورود ناموفق بود');
      }

      accessToken.value = data.value.access;
      refreshToken.value = data.value.refresh;

      localStorage.setItem('accessToken', data.value.access);
      localStorage.setItem('refreshToken', data.value.refresh);

      router.push('/dashboard');
    } catch (err) {
      throw err;
    }
  };

  const logout = () => {
    accessToken.value = null;
    refreshToken.value = null;
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    router.push('/login');
  };

  return {
    accessToken,
    refreshToken,
    login,
    logout,
  };
};
