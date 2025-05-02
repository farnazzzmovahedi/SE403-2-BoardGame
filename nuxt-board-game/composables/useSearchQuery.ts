import { ref } from 'vue'

const searchQuery = ref('')

export function useSearchQuery() {
  return {
    searchQuery
  }
}
