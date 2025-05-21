// composables/useFilterBar.ts
import { ref } from 'vue'

const isFilterBarOpen = ref(false)

export function useFilterBar() {
  
  return {
    isFilterBarOpen,
    toggleFilterBar: () => {
      isFilterBarOpen.value = !isFilterBarOpen.value
    },
    openFilterBar: () => {
      isFilterBarOpen.value = true
    },
    closeFilterBar: () => {
      isFilterBarOpen.value = false
    },
  }
}
