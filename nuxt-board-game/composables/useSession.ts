import { ref } from "vue";
import { ElMessage } from "element-plus";
import { useFetch } from "#app";
import { useAuth } from "~/composables/useAuth";
import type {
  TableInfo,
  GameItemResponse,
  SessionListItem,
  CreateSessionRequest,
  SessionDetailResponse,
  UpdateSessionRequest,
  SessionCustomer
} from "~/types/api";
import { toPersianDigits } from "./usePersianText";

const showAddSessionModal = ref(false);
const showEditSessionModal = ref(false);
const tableList = ref<TableInfo[]>([]);
const gameList = ref<GameItemResponse[]>([]);
const isEditMode = ref(false);
const editingSessionId = ref<number | null>(null);
const sessions = ref<SessionListItem[]>([]);
const currentSessionDetail = ref<SessionDetailResponse | null>(null);

const addSessionForm = ref<CreateSessionRequest>({
  table_id: 0,
  start_date: "",
  start_time: "",
  customer_count: 0,
  games: [],
});

const editSessionForm = ref<UpdateSessionRequest>({
  customers: [],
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
      games: [],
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
    if (
      !sessionData.start_date ||
      !sessionData.table_id ||
      !sessionData.start_time
    ) {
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
    const end_date = now.toLocaleDateString("en-CA"); // Returns YYYY-MM-DD in local timezone

    // Format time in local timezone (HH:MM:SS)
    const end_time = now.toLocaleTimeString("en-US", {
      hour12: false,
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });

    console.log("Local Date:", end_date);
    console.log("Local Time:", end_time);

    const payload = {
      end_date,
      end_time,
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

  const deleteSession = async (sessionId: number) => {
    loading.value = true;
    const token = accessToken.value || localStorage.getItem("accessToken");

    const { error } = await useFetch(`${apiBase}sessions/${sessionId}/`, {
      method: "DELETE",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (error.value) {
      ElMessage.error("خطا در حذف سشن");
    } else {
      ElMessage.success("سشن با موفقیت حذف شد");
      await fetchSessions();
    }

    loading.value = false;
  };

  const fetchSessionDetail = async (sessionId: number) => {
    loading.value = true;
    const token = accessToken.value || localStorage.getItem("accessToken");

    const { data, error } = await useFetch(`${apiBase}sessions/${sessionId}/`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (error.value) {
      ElMessage.error("خطا در دریافت جزئیات سشن");
      loading.value = false;
      return null;
    } else {
      currentSessionDetail.value = data.value as SessionDetailResponse;
      loading.value = false;
      return data.value as SessionDetailResponse;
    }
  };

  const openEditSessionModal = async (sessionId: number) => {
    editingSessionId.value = sessionId;
    const sessionDetail = await fetchSessionDetail(sessionId);
  
    if (sessionDetail) {
      // Convert default customer names to Persian
      const processedCustomers = sessionDetail.customers.map(customer => {
        if (customer.name) {
          const match = customer.name.match(/^مشتری (\d+)$/);
          if (match) {
            const number = match[1];
            return {
              ...customer,
              name: `مشتری ${toPersianDigits(number)}`
            };
          }
        }
        return customer;
      });

      // Extract game IDs from the game objects if games is an array of objects
      let gameIds: number[] = [];
      
      if (Array.isArray(sessionDetail.games)) {
        if (sessionDetail.games.length > 0) {
          if (typeof sessionDetail.games[0] === 'object') {
            // If games is an array of objects with cafe_game_id
            if ('cafe_game_id' in sessionDetail.games[0]) {
              gameIds = sessionDetail.games.map((game: any) => game.cafe_game_id);
            } else {
              console.error("Unexpected game object structure:", sessionDetail.games[0]);
            }
          } else {
            // If games is already an array of numbers
            gameIds = sessionDetail.games as unknown as number[];
          }
        }
      }
      
      console.log("Extracted game IDs:", gameIds);
      console.log("Customers:", sessionDetail.customers);
      
      editSessionForm.value = {
        customers: processedCustomers,
        games: gameIds
      };
      
      showEditSessionModal.value = true;
    }
  };

  const closeEditSessionModal = () => {
    showEditSessionModal.value = false;
    editingSessionId.value = null;
    currentSessionDetail.value = null;
  };

  const updateSession = async (sessionData: UpdateSessionRequest) => {
    if (!editingSessionId.value) {
      ElMessage.warning("شناسه سشن نامعتبر است");
      return;
    }

    loading.value = true;
    const token = accessToken.value || localStorage.getItem("accessToken");

    const { error } = await useFetch(`${apiBase}sessions/${editingSessionId.value}/`, {
      method: "PUT",
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: sessionData,
    });

    if (error.value) {
      ElMessage.error("خطا در ویرایش سشن");
    } else {
      ElMessage.success("سشن با موفقیت ویرایش شد");
      closeEditSessionModal();
      await fetchSessions();
    }

    loading.value = false;
  };

  const addCustomerToSession = () => {
    const now = new Date();
    const joinTime = now.toLocaleTimeString("en-US", {
      hour12: false,
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
    
    const newCustomer: SessionCustomer = {
      name: `مشتری ${toPersianDigits(editSessionForm.value.customers.length + 1)}`,
      join_time: joinTime,
      leave_time: null
    };
  
    editSessionForm.value.customers.push(newCustomer);
  };

  const removeCustomerFromSession = (customerId: number) => {
    editSessionForm.value.customers = editSessionForm.value.customers.filter(
      customer => customer.customer_id !== customerId
    );
  };

  const setCustomerLeaveTime = (customerId: number) => {
    const now = new Date();
    
    // Format time in local timezone (HH:MM:SS)
    const leaveTime = now.toLocaleTimeString("en-US", {
      hour12: false,
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
    
    editSessionForm.value.customers = editSessionForm.value.customers.map(customer => {
      if (customer.customer_id === customerId) {
        return { ...customer, leave_time: leaveTime };
      }
      return customer;
    });
  };

  const clearCustomerLeaveTime = (customerId: number) => {
    editSessionForm.value.customers = editSessionForm.value.customers.map(customer => {
      if (customer.customer_id === customerId) {
        return { ...customer, leave_time: null };
      }
      return customer;
    });
  };

  return {
    addSessionForm,
    editSessionForm,
    showAddSessionModal,
    showEditSessionModal,
    loading,
    editingSessionId,
    isEditMode,
    currentSessionDetail,
    openAddSessionModal,
    closeAddSessionModal,
    openEditSessionModal,
    closeEditSessionModal,
    submitSession,
    updateSession,
    setTables,
    setGames,
    completeSession,
    deleteSession,
    sessions,
    fetchSessions,
    fetchSessionDetail,
    addCustomerToSession,
    removeCustomerFromSession,
    setCustomerLeaveTime,
    clearCustomerLeaveTime
  };
}
