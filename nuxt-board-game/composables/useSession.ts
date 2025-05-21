import { ref } from "vue";
import { ElMessage } from "element-plus";
import { useFetch } from "#app";
import { useAuth } from "~/composables/useAuth";
import type { TableInfo, GameItemResponse, SessionListItem, CreateSessionRequest } from "~/types/api";

const showAddSessionModal = ref(false);
const tableList = ref<TableInfo[]>([]);
const gameList = ref<GameItemResponse[]>([]);
const isEditMode = ref(false);
const editingSessionId = ref<number | null>(null);
const sessions = ref<SessionListItem[]>([]);

const addSessionForm = ref<CreateSessionRequest>({
  table_id: 0,
  start_date: "",
  start_time: "",
  customer_count: 0,
  games: []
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
      table_id: 0,
      start_date: "",
      start_time: "",
      customer_count: 0,
      games: []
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

  const submitSession = async (sessionData: CreateSessionRequest) => {
    if (!sessionData.start_date || !sessionData.table_id || !sessionData.start_time ) {
      ElMessage.warning("لطفاً تاریخ، ساعت شروع، میز و بازی‌ها را مشخص کنید");
      return;
    }

    loading.value = true;
    const token = accessToken.value || localStorage.getItem("accessToken");

    const url = isEditMode.value
      ? `${apiBase}sessions/${editingSessionId.value}/`
      : `${apiBase}sessions/`;

    const method = isEditMode.value ? "PUT" : "POST";

    const { error } = await useFetch(url, {
      method,
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: sessionData,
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
      await fetchSessions();
    }

    loading.value = false;
  };

  const fetchSessions = async () => {
    loading.value = true;
    const token = accessToken.value || localStorage.getItem("accessToken");

    const { data, error } = await useFetch(`${apiBase}sessions/`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (error.value) {
      ElMessage.error("خطا در دریافت لیست سشن‌ها");
    } else {
      sessions.value = data.value as SessionListItem[];
    }

    loading.value = false;
  };

  const completeSession = async (row: SessionListItem) => {
    const token = accessToken.value || localStorage.getItem("accessToken");

    // Get current date and time in the required format
    const now = new Date();
    
    // Format date in local timezone (YYYY-MM-DD)
    const end_date = now.toLocaleDateString('en-CA'); // Returns YYYY-MM-DD in local timezone
    
    // Format time in local timezone (HH:MM:SS)
    const end_time = now.toLocaleTimeString('en-US', {
      hour12: false,
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });

    console.log('Local Date:', end_date);
    console.log('Local Time:', end_time);

    const payload = {
      end_date,
      end_time
    };

    const url = `${apiBase}sessions/${row.session_id}/`;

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
      await fetchSessions();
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
    completeSession,
    sessions,
    fetchSessions
  };
} 