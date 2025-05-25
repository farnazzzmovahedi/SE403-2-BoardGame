// composables/useTable.ts
import { ref } from "vue";
import { useAuth } from "~/composables/useAuth";
import { useFetch, useRuntimeConfig } from "#imports";
import { ElMessage } from "element-plus";
import type { TableInfo } from "~/types/api";

const isModalOpen = ref(false);
const isDeleteTableModalOpen = ref(false);

const tableList = ref<TableInfo[]>([]);
const tableNumber = ref("");
const capacity = ref<number | null>(null);
const errorMessage = ref("");
const tableSessionData = ref(null);

export function useTable() {
  const config = useRuntimeConfig();
  const { user, accessToken } = useAuth();

  const openTableModal = () => {
    tableNumber.value = "";
    capacity.value = null;
    errorMessage.value = "";
    isModalOpen.value = true;
  };
  const openDeleteTableModal = () => {
    errorMessage.value = "";
    isDeleteTableModalOpen.value = true;
    console.log("dwdw");
    
  };

  const closeTableModal = () => {
    isModalOpen.value = false;
  };
  const closeDeleteTableModal = () => {
    isDeleteTableModalOpen.value = false;
  };

  const fetchTables = async () => {
    const { user, accessToken } = useAuth();
    const config = useRuntimeConfig();

    // Wait a bit for user data to be available
    let attempts = 0;
    while (!user.value?.cafe?.cafe_id && attempts < 5) {
      await new Promise(resolve => setTimeout(resolve, 500));
      attempts++;
    }

    const cafeId = user.value?.cafe?.cafe_id;
    if (!cafeId) {
      ElMessage.error("مشخصات کافه یافت نشد. لطفاً صفحه را رفرش کنید.");
      return;
    }

    const token = accessToken.value || localStorage.getItem("accessToken");
    if (!token) {
      ElMessage.error("توکن دسترسی یافت نشد. لطفاً دوباره وارد شوید.");
      return;
    }

    const { data, error } = await useFetch<TableInfo[]>(
      `${config.public.apiBase}tables/`,
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (error.value) {
      ElMessage.error("مشکلی در دریافت لیست میزها پیش آمده است");
      console.error(error.value);
      return;
    }

    tableList.value = data.value ?? [];
  };

  const fetchTableSession = async (tableId: number) => {
    const token = accessToken.value || localStorage.getItem("accessToken");
    if (!token) {
      return null;
    }

    const { data, error } = await useFetch(
      `${config.public.apiBase}tables/${tableId}/session/`,
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (error.value) {
      console.error("Error fetching table session:", error.value);
      return null;
    }

    return data.value;
  };

  const saveTable = async () => {
    errorMessage.value = "";

    const trimmedNumber = tableNumber.value.trim();

    if (!trimmedNumber) {
      errorMessage.value = "شماره میز را وارد کنید";
      return false;
    }

    const number = Number(trimmedNumber);
    if (isNaN(number)) {
      errorMessage.value = "شماره میز باید عددی باشد";
      return false;
    }

    if (tableList.value.some((t) => t.table_number === number)) {
      errorMessage.value = "میزی با این شماره قبلاً ثبت شده است";
      return false;
    }

    if (!capacity.value) {
      errorMessage.value = "ظرفیت را وارد کنید";
      return false;
    }

    const cafeId = user.value?.cafe?.cafe_id;
    if (!cafeId) {
      ElMessage.error("مشخصات کافه یافت نشد");
      return false;
    }

    const payload = {
      table_number: number,
      capacity: capacity.value,
    };

    const { data, error } = await useFetch<TableInfo>(
      `${config.public.apiBase}tables/`,
      {
        method: "POST",
        body: payload,
        headers: {
          Authorization: `Bearer ${
            accessToken.value || localStorage.getItem("accessToken")
          }`,
        },
      }
    );

    if (error.value) {
      ElMessage.error("مشکلی در ذخیره‌سازی میز به‌وجود آمده است");
      console.error(error.value);
      return false;
    }

    // افزودن میز جدید به لیست
    tableList.value.push(data.value!);

    ElMessage.success("میز با موفقیت اضافه شد");
    closeTableModal();
    return true;
  };
  const deleteTable = async (id: number) => {
    const cafeId = user.value?.cafe?.cafe_id;
    if (!cafeId || !id) {
      ElMessage.error("مشخصات لازم برای حذف میز ناقص است");
      return;
    }

    const { error } = await useFetch(
      `${config.public.apiBase}tables/${id}/`,
      {
        method: "DELETE",
        headers: {
          Authorization: `Bearer ${
            accessToken.value || localStorage.getItem("accessToken")
          }`,
        },
      }
    );

    if (error.value) {
      ElMessage.error("خطا در حذف میز");
      console.error(error.value);
      return;
    }

    // حذف میز از لیست لوکال
    tableList.value = tableList.value.filter((t) => t.table_id !== id);

    ElMessage.success("میز با موفقیت حذف شد");
    closeDeleteTableModal();
  };

  return {
    isModalOpen,
    isDeleteTableModalOpen,
    tableList,
    tableNumber,
    capacity,
    errorMessage,
    tableSessionData,

    openTableModal,
    openDeleteTableModal,
    closeDeleteTableModal,
    closeTableModal,
    fetchTables,
    fetchTableSession,
    saveTable,
    deleteTable
  };
}
