import { ref } from 'vue';
import { ElMessage } from 'element-plus';
import { useFetch } from '#app';
import { useAuth } from './useAuth';
import type { InvoiceResponse, CreateInvoiceRequest } from '~/types/api';

export function useFactor() {
  const loading = ref(false);
  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;
  const { accessToken } = useAuth();

  const createFactor = async (factorData: CreateInvoiceRequest) => {
    loading.value = true;
    const token = accessToken.value || localStorage.getItem('accessToken');

    try {
      const { data, error } = await useFetch<InvoiceResponse>(`${apiBase}invoices/session/`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: factorData,
      });

      if (error.value) {
        throw new Error('خطا در ایجاد فاکتور');
      }

      return data.value;
    } catch (err) {
      ElMessage.error('خطا در ایجاد فاکتور');
      throw err;
    } finally {
      loading.value = false;
    }
  };

  const getFactor = async (sessionId: number) => {
    loading.value = true;
    const token = accessToken.value || localStorage.getItem('accessToken');

    try {
      const { data, error } = await useFetch<InvoiceResponse>(`${apiBase}invoices/session/${sessionId}/`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (error.value) {
        throw new Error('خطا در دریافت اطلاعات فاکتور');
      }

      return data.value;
    } catch (err) {
      ElMessage.error('خطا در دریافت اطلاعات فاکتور');
      throw err;
    } finally {
      loading.value = false;
    }
  };

  const updateFactor = async (sessionId: number, factorData: Partial<CreateInvoiceRequest>) => {
    loading.value = true;
    const token = accessToken.value || localStorage.getItem('accessToken');

    try {
      const { data, error } = await useFetch<InvoiceResponse>(`${apiBase}invoices/session/${sessionId}/`, {
        method: 'PUT',
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: factorData,
      });

      if (error.value) {
        throw new Error('خطا در بروزرسانی فاکتور');
      }

      ElMessage.success('فاکتور با موفقیت بروزرسانی شد');
      return data.value;
    } catch (err) {
      ElMessage.error('خطا در بروزرسانی فاکتور');
      throw err;
    } finally {
      loading.value = false;
    }
  };

  const deleteFactor = async (sessionId: number) => {
    loading.value = true;
    const token = accessToken.value || localStorage.getItem('accessToken');

    try {
      const { error } = await useFetch(`${apiBase}invoices/session/${sessionId}/`, {
        method: 'DELETE',
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (error.value) {
        throw new Error('خطا در حذف فاکتور');
      }

      ElMessage.success('فاکتور با موفقیت حذف شد');
    } catch (err) {
      ElMessage.error('خطا در حذف فاکتور');
      throw err;
    } finally {
      loading.value = false;
    }
  };

  return {
    loading,
    createFactor,
    getFactor,
    updateFactor,
    deleteFactor,
  };
} 