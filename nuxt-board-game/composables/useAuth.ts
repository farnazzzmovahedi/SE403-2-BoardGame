import { useRouter } from 'vue-router';
import { useState, useRuntimeConfig, useCookie } from '#app';
import type { LoginResponse, UserResponse } from '~/types/api';

export const useAuth = () => {
  const accessToken = useState<string | null>('accessToken', () => null);
  const refreshToken = useState<string | null>('refreshToken', () => null);
  const user = useState<UserResponse | null>('user', () => null);

  const accessTokenCookie = useCookie<string | null>('accessToken', { sameSite: 'lax' });
  const refreshTokenCookie = useCookie<string | null>('refreshToken', { sameSite: 'lax' });

  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;
  const router = useRouter();

  // 👉 متود برای initialize کردن اطلاعات از localStorage و cookie
  const authInit = () => {
    if (process.client) {
      const savedAccessToken = localStorage.getItem('accessToken');
      const savedRefreshToken = localStorage.getItem('refreshToken');
      const savedUser = localStorage.getItem('user');

      accessToken.value = savedAccessToken || accessTokenCookie.value;
      refreshToken.value = savedRefreshToken || refreshTokenCookie.value;

      if (savedUser) {
        user.value = JSON.parse(savedUser);
      }
    } else {
      // در SSR فقط از کوکی می‌خونیم
      accessToken.value = accessTokenCookie.value;
      refreshToken.value = refreshTokenCookie.value;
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

      // ذخیره در localStorage
      if (process.client) {
        localStorage.setItem('accessToken', data.value.access);
        localStorage.setItem('refreshToken', data.value.refresh);
      }

      // ذخیره در cookie
      accessTokenCookie.value = data.value.access;
      refreshTokenCookie.value = data.value.refresh;

      await fetchUser();
      router.push('/tables');
    } catch (err) {
      throw err;
    }
  };

  const logout = () => {
    accessToken.value = null;
    refreshToken.value = null;
    user.value = null;

    // پاک کردن localStorage
    if (process.client) {
      localStorage.removeItem('accessToken');
      localStorage.removeItem('refreshToken');
      localStorage.removeItem('user');
    }

    // پاک کردن cookie
    accessTokenCookie.value = null;
    refreshTokenCookie.value = null;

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
