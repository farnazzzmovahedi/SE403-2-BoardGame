// composables/useReservation.ts
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { useFetch } from "#app";
import { useAuth } from "~/composables/useAuth";
import type { ReservationInfo } from "~/types/api";
const showAddReservationModal = ref(false);

export function useReservation() {
  const loading = ref(false);

  const addReservationForm = ref<ReservationInfo>({
    customer_name: "",
    customer_phone: "",
    number_of_people: 1,
    start_time: "",
    end_time: "",
    created_at: "",
    status: "رزرو",
    table_id: 1,
    reservation_id: 1,
  });

  const resetForm = () => {
    addReservationForm.value = {
      customer_name: "",
      customer_phone: "",
      number_of_people: 1,
      start_time: "",
      end_time: "",
      created_at: "",
      status: "رزرو",
      table_id: 1,
      reservation_id: 1,
    };
  };

  const openAddReservationModal = () => {
    resetForm();
    showAddReservationModal.value = true;
    console.log("dwa");
    
  };

  const closeAddReservationModal = () => {
    showAddReservationModal.value = false;
  };

  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;
  const { accessToken } = useAuth();

  const submitReservation = async () => {
    if (
      !addReservationForm.value.start_time ||
      !addReservationForm.value.table_id
    ) {
      ElMessage.warning("لطفاً ساعت شروع و میز را مشخص کنید");
      return;
    }

    loading.value = true;

    const token = accessToken.value || localStorage.getItem("accessToken");
    const { error } = await useFetch(`${apiBase}reservations/`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: addReservationForm.value,
    });

    if (error.value) {
      ElMessage.error("خطا در ثبت رزرو");
    } else {
      ElMessage.success("رزرو با موفقیت ثبت شد");
      closeAddReservationModal();
    }

    loading.value = false;
  };

  return {
    addReservationForm,
    showAddReservationModal,
    loading,
    openAddReservationModal,
    closeAddReservationModal,
    submitReservation,
  };
}
