import { ref } from "vue";

const activeTab = ref("sessions"); // Default can be 'sessions' or another initial tab

export function useManagement() {
  const setActiveTab = (tabName: string) => {
    activeTab.value = tabName;
  };

  return {
    activeTab,
    setActiveTab, // Expose the new function
  };
}
