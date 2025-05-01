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

  // 👉 متود برای initialize کردن اطلاعات از localStorage
  const authInit = () => {
    if (process.client) {
      const savedAccessToken = localStorage.getItem('accessToken');
      const savedRefreshToken = localStorage.getItem('refreshToken');
      const savedUser = localStorage.getItem('user');

      if (savedAccessToken) accessToken.value = savedAccessToken;
      if (savedRefreshToken) refreshToken.value = savedRefreshToken;
      if (savedUser) user.value = JSON.parse(savedUser);
    }
  };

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

      if (process.client) {
        localStorage.setItem('accessToken', data.value.access);
        localStorage.setItem('refreshToken', data.value.refresh);
      }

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

    if (process.client) {
      localStorage.removeItem('accessToken');
      localStorage.removeItem('refreshToken');
      localStorage.removeItem('user');
    }

    router.push('/login');
  };

  const fetchUser = async () => {
    if (!accessToken.value || user.value) return;

    const { data, error, status } = await useFetch<UserResponse>(`${apiBase}me/`, {
      headers: {
        Authorization: `Bearer ${accessToken.value}`,
      },
      watch: false,
    });

    if (error.value || !data.value) {
      console.error('خطا در گرفتن اطلاعات کاربر', error.value);

      if (Number(status.value) === 401) {
        logout();
      }

      return;
    }

    user.value = data.value;

    if (process.client) {
      localStorage.setItem('user', JSON.stringify(data.value));
    }
  };

  return {
    accessToken,
    refreshToken,
    user,
    login,
    logout,
    fetchUser,
    authInit, // 👈 اینجا خروجی میدیم
  };
};
