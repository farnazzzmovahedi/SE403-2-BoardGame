// composables/useReservation.ts
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { useFetch } from "#app";
import { useAuth } from "~/composables/useAuth";
import type { ReservationInfo, TableInfo } from "~/types/api";

interface Reservation {
  reservation_id: number;
  table_number: string;
  customer_name: string;
  customer_phone: string;
  number_of_people: number;
  cafe_game: {
    cafe_game_id: number;
    game_name: string;
  };
  status: string;
  start_date: string;
  start_clock: string;
  end_date: string | null;
  end_clock: string | null;
  created_date: string;
  created_clock: string;
}

const showAddReservationModal = ref(false);
const tableList = ref<TableInfo[]>([]);
const isEditMode = ref(false);
const editingReservationId = ref<number | null>(null);
const addReservationForm = ref<ReservationInfo>({
  table_number: "",
  customer_name: "",
  customer_phone: "",
  start_date: "",
  start_clock: "",
  end_date: "",
  end_clock: "",
  number_of_people: 0,
  status: "رزرو شده",
  created_date: null,
  created_clock: null,
  cafe_game_id: null,
});

export function useReservation() {
  const upcomingReservations = ref<{ [key: number]: Reservation }>({});
  const loading = ref(false);

  const setTables = (tables: TableInfo[]) => {
    tableList.value = tables;
  };

  const resetForm = () => {
    addReservationForm.value = {
      table_number: "",
      customer_name: "",
      customer_phone: "",
      start_date: "",
      start_clock: "",
      end_date: "",
      end_clock: "",
      number_of_people: 0,
      status: "رزرو شده",
      created_date: null,
      created_clock: null,
      cafe_game_id: null,
    };
  };

  const completeTheReservation = async (row: ReservationInfo) => {
    const token = accessToken.value || localStorage.getItem("accessToken");

    const selectedTable = tableList.value.find(
      (t) => t.table_number === parseInt(row.table_number)
    );
    console.log(selectedTable?.table_number);
    console.log(selectedTable?.table_id);

    if (!selectedTable) {
      ElMessage.error("میز انتخاب‌شده یافت نشد");
      loading.value = false;
      return;
    }

    const payload = {
      status: "تکمیل شده",
    };

    const url = `${apiBase}reservations/${editingReservationId.value}/`;

    const method = "PUT";

    const { error } = await useFetch(url, {
      method,
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: payload,
    });

    if (error.value) {
      ElMessage.error("خطا در تکمیل رزرو");
    } else {
      ElMessage.success("رزرو با موفقیت تکمیل شد");
    }
  };

  const openAddReservationModal = () => {
    resetForm();
    showAddReservationModal.value = true;
  };

  const closeAddReservationModal = () => {
    showAddReservationModal.value = false;
  };

  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;
  const { accessToken } = useAuth();

  const submitReservation = async () => {
    if (
      !addReservationForm.value.start_date ||
      !addReservationForm.value.table_number ||
      !addReservationForm.value.start_clock
    ) {
      ElMessage.warning("لطفاً تاریخ، ساعت شروع و میز را مشخص کنید");
      return;
    }

    loading.value = true;

    const token = accessToken.value || localStorage.getItem("accessToken");

    // تبدیل تاریخ و ساعت به ISO
    const localDateTime = new Date(
      `${addReservationForm.value.start_date}T${addReservationForm.value.start_clock}`
    );
    const start_time_iso = localDateTime.toISOString();

    // پیدا کردن table_id از table_number
    const selectedTable = tableList.value.find(
      (t) => t.table_number === parseInt(addReservationForm.value.table_number)
    );

    if (!selectedTable) {
      ElMessage.error("میز انتخاب‌شده یافت نشد");
      loading.value = false;
      return;
    }

    // آماده‌سازی payload نهایی
    const payload = {
      table_id: selectedTable.table_id,
      customer_name: addReservationForm.value.customer_name,
      customer_phone: addReservationForm.value.customer_phone,
      start_time: start_time_iso,
      number_of_people: addReservationForm.value.number_of_people,
      cafe_game_id: addReservationForm.value.cafe_game_id
    };

    const url = isEditMode.value
      ? `${apiBase}reservations/${editingReservationId.value}/`
      : `${apiBase}reservations/`;

    const method = isEditMode.value ? "PUT" : "POST";

    const { error } = await useFetch(url, {
      method,
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: payload,
    });

    if (error.value) {
      ElMessage.error(
        isEditMode.value ? "خطا در ویرایش رزرو" : "خطا در ثبت رزرو"
      );
    } else {
      ElMessage.success(
        isEditMode.value ? "رزرو با موفقیت ویرایش شد" : "رزرو با موفقیت ثبت شد"
      );
      closeAddReservationModal();
      await fetchReservations(); // <-- Add this line
    }
    isEditMode.value = false;
    loading.value = false;
  };

  const fetchTableReservations = async (tableId: number) => {
    loading.value = true;
    const token = accessToken.value || localStorage.getItem("accessToken");

    const { data, error } = await useFetch(`${apiBase}tables/${tableId}/reservations/upcoming/`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (error.value) {
      ElMessage.error("خطا در دریافت اطلاعات رزرو");
    } else {
      upcomingReservations.value[tableId] = data.value as Reservation;
    }

    loading.value = false;
  };

  // Add a new ref to hold all reservations
  const reservations = ref<ReservationInfo[]>([]);

  // Add fetchReservations method
  const fetchReservations = async () => {
    loading.value = true;
    const token = accessToken.value || localStorage.getItem("accessToken");
    const { data, error } = await useFetch<ReservationInfo[]>(
      `${apiBase}reservations/`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (error.value) {
      ElMessage.error("خطا در دریافت اطلاعات رزروها");
      loading.value = false;
      return;
    }

    if (data.value) {
      reservations.value = data.value;
    }

    loading.value = false;
  };

  return {
    addReservationForm,
    showAddReservationModal,
    loading,
    editingReservationId,
    isEditMode,
    openAddReservationModal,
    closeAddReservationModal,
    submitReservation,
    setTables,
    completeTheReservation,
    upcomingReservations,
    fetchTableReservations,
    fetchReservations, // <-- Return this
    reservations,      // <-- Return this
    
  };
}
