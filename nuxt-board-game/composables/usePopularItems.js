import { ref, computed } from 'vue'

export const usePopularItems = () => {
  const activeTab = ref('month')

  // Example data: in reality, this would come from an API
  const allItems = [
    { id: 1, name: 'شطرنج', plays: 45, image: 'chess.png', playedAt: '2025-05-10' },
    { id: 2, name: 'پانتومیم', plays: 38, image: 'pantomime.png', playedAt: '2025-04-01' },
    { id: 3, name: 'دژ', plays: 120, image: 'castle.png', playedAt: '2024-12-22' },
    { id: 4, name: 'کدنیمز', plays: 110, image: 'codenames.png', playedAt: '2023-11-15' },
    { id: 5, name: 'ارباب حلقه‌ها', plays: 215, image: 'wingspan.png', playedAt: '2022-07-10' },
    { id: 6, name: 'شب مافیا', plays: 190, image: 'mafia.png', playedAt: '2021-09-01' },
  ]

  function isInLastMonth(dateStr) {
    const now = new Date()
    const played = new Date(dateStr)
    const oneMonthAgo = new Date(now)
    oneMonthAgo.setMonth(now.getMonth() - 1)
    return played >= oneMonthAgo
  }

  function isInLastYear(dateStr) {
    const now = new Date()
    const played = new Date(dateStr)
    const oneYearAgo = new Date(now)
    oneYearAgo.setFullYear(now.getFullYear() - 1)
    return played >= oneYearAgo
  }

  const filteredItems = computed(() => {
    let filtered

    if (activeTab.value === 'month') {
      filtered = allItems.filter(item => isInLastMonth(item.playedAt))
    } else if (activeTab.value === 'year') {
      filtered = allItems.filter(item => isInLastYear(item.playedAt))
    } else {
      filtered = [...allItems]
    }

    return filtered.sort((a, b) => b.plays - a.plays)
  })

  return {
    activeTab,
    filteredItems
  }
} 