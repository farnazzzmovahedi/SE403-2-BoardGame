// composables/useTable.ts
import { ref } from "vue";
import { useAuth } from "~/composables/useAuth";
import { useFetch, useRuntimeConfig } from "#imports";
import { ElMessage } from "element-plus";
import type { TableInfo } from "~/types/api";

const isModalOpen = ref(false);

const tableList = ref<TableInfo[]>([]);
const tableNumber = ref("");
const capacity = ref<number | null>(null);
const errorMessage = ref("");

export function useTable() {
  const config = useRuntimeConfig();
  const { user, accessToken } = useAuth();

  const openTableModal = () => {
    tableNumber.value = "";
    capacity.value = null;
    errorMessage.value = "";
    isModalOpen.value = true;
  };

  const closeTableModal = () => {
    isModalOpen.value = false;
  };

  const fetchTables = async () => {
    const { user, accessToken } = useAuth();
    const config = useRuntimeConfig();

    const cafeId = user.value?.cafe?.cafe_id;
    if (!cafeId) return;

    const { data, error } = await useFetch<TableInfo[]>(
      `${config.public.apiBase}cafes/${cafeId}/tables/`,
      {
        headers: {
          Authorization: `Bearer ${
            accessToken.value || localStorage.getItem("accessToken")
          }`,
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
      `${config.public.apiBase}cafes/${cafeId}/tables/`,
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

  return {
    isModalOpen,
    tableList,
    tableNumber,
    capacity,
    errorMessage,

    openTableModal,
    closeTableModal,
    fetchTables,
    saveTable,
  };
}
