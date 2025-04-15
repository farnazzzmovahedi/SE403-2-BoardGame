import { useRouter } from 'vue-router';
import { useState, useRuntimeConfig } from '#app';
import type { LoginResponse, UserResponse } from '~/types/api';

export const useAuth = () => {
  const accessToken = useState<string | null>('accessToken', () => null);
  const refreshToken = useState<string | null>('refreshToken', () => null);
  const user = useState<UserResponse | null>('user', () => null);

  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;

  const router = useRouter();

  const login = async (username: string, password: string) => {
    try {
      const { data, error } = await useFetch<LoginResponse>(`${apiBase}token/`, {
        method: 'POST',
        body: { username, password },
        watch: false,
      });

      if (error.value || !data.value) {
        throw new Error('ورود ناموفق بود');
      }

      accessToken.value = data.value.access;
      refreshToken.value = data.value.refresh;

      localStorage.setItem('accessToken', data.value.access);
      localStorage.setItem('refreshToken', data.value.refresh);

      // بعد از login اطلاعات کاربر رو بگیر
      await fetchUser();

      router.push('/dashboard');
    } catch (err) {
      throw err;
    }
  };

  const logout = () => {
    accessToken.value = null;
    refreshToken.value = null;
    user.value = null;
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    router.push('/login');
  };

  const fetchUser = async () => {
    console.log("momomomom");

    if (!accessToken.value || user.value) return;
    console.log("heheheheh");
    

    const { data, error } = await useFetch<UserResponse>(`${apiBase}me/`, {
      headers: {
        Authorization: `Bearer ${accessToken.value}`,
      },
      watch: false,
    });

    if (error.value || !data.value) {
      console.error('خطا در گرفتن اطلاعات کاربر', error.value);
      return;
    }

    user.value = data.value;
  };

  return {
    accessToken,
    refreshToken,
    user,
    login,
    logout,
    fetchUser,
  };
};
