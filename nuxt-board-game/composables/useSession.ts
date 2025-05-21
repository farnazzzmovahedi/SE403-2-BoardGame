import { ref } from "vue";
import { ElMessage } from "element-plus";
import { useFetch } from "#app";
import { useAuth } from "~/composables/useAuth";
import type { SessionInfo, TableInfo, GameItemResponse } from "~/types/api";

const showAddSessionModal = ref(false);
const tableList = ref<TableInfo[]>([]);
const gameList = ref<GameItemResponse[]>([]);
const isEditMode = ref(false);
const editingSessionId = ref<number | null>(null);

const addSessionForm = ref<SessionInfo>({
  table_number: "",
  customer_name: "",
  start_date: "",
  start_clock: "",
  end_date: null,
  end_clock: null,
  number_of_people: 0,
  status: "فعال",
  games: [],
  customers: []
});

export function useSession() {
  const setTables = (tables: TableInfo[]) => {
    tableList.value = tables;
  };

  const setGames = (games: GameItemResponse[]) => {
    gameList.value = games;
  };

  const loading = ref(false);

  const resetForm = () => {
    addSessionForm.value = {
      table_number: "",
      customer_name: "",
      start_date: "",
      start_clock: "",
      end_date: null,
      end_clock: null,
      number_of_people: 0,
      status: "فعال",
      games: [],
      customers: []
    };
  };

  const openAddSessionModal = () => {
    resetForm();
    showAddSessionModal.value = true;
  };

  const closeAddSessionModal = () => {
    showAddSessionModal.value = false;
  };

  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;
  const { accessToken } = useAuth();

  const submitSession = async () => {
    if (
      !addSessionForm.value.start_date ||
      !addSessionForm.value.table_number ||
      !addSessionForm.value.start_clock ||
      !addSessionForm.value.games.length
    ) {
      ElMessage.warning("لطفاً تاریخ، ساعت شروع، میز و بازی‌ها را مشخص کنید");
      return;
    }

    loading.value = true;

    const token = accessToken.value || localStorage.getItem("accessToken");

    // تبدیل تاریخ و ساعت به ISO
    const localDateTime = new Date(
      `${addSessionForm.value.start_date}T${addSessionForm.value.start_clock}`
    );
    const start_time_iso = localDateTime.toISOString();

    // پیدا کردن table_id از table_number
    const selectedTable = tableList.value.find(
      (t) => t.table_number === parseInt(addSessionForm.value.table_number)
    );

    if (!selectedTable) {
      ElMessage.error("میز انتخاب‌شده یافت نشد");
      loading.value = false;
      return;
    }

    // آماده‌سازی payload نهایی
    const payload = {
      table_id: selectedTable.table_id,
      customer_name: addSessionForm.value.customer_name,
      start_time: start_time_iso,
      number_of_people: addSessionForm.value.number_of_people,
      games: addSessionForm.value.games.map(game => game.cafe_game_id)
    };

    const url = isEditMode.value
      ? `${apiBase}sessions/${editingSessionId.value}/`
      : `${apiBase}sessions/`;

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
        isEditMode.value ? "خطا در ویرایش سشن" : "خطا در ثبت سشن"
      );
    } else {
      ElMessage.success(
        isEditMode.value ? "سشن با موفقیت ویرایش شد" : "سشن با موفقیت ثبت شد"
      );
      closeAddSessionModal();
    }

    loading.value = false;
  };

  const completeSession = async (row: SessionInfo) => {
    const token = accessToken.value || localStorage.getItem("accessToken");

    const selectedTable = tableList.value.find(
      (t) => t.table_number === parseInt(row.table_number)
    );
    
    if (!selectedTable) {
      ElMessage.error("میز انتخاب‌شده یافت نشد");
      loading.value = false;
      return;
    }

    const payload = {
      status: "پایان یافته",
      end_time: new Date().toISOString()
    };

    const url = `${apiBase}sessions/${editingSessionId.value}/`;

    const { error } = await useFetch(url, {
      method: "PUT",
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: payload,
    });

    if (error.value) {
      ElMessage.error("خطا در تکمیل سشن");
    } else {
      ElMessage.success("سشن با موفقیت تکمیل شد");
    }
  };

  return {
    addSessionForm,
    showAddSessionModal,
    loading,
    editingSessionId,
    isEditMode,
    openAddSessionModal,
    closeAddSessionModal,
    submitSession,
    setTables,
    setGames,
    completeSession
  };
} 