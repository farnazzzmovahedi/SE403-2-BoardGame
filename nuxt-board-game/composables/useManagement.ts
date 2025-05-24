import { ref } from "vue";

const activeTab = ref("sessions");

export function useManagement() {
  return {
    activeTab,
  };
}
