<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import GameDescription from '@/components/GameDescription.vue'

const route = useRoute()
const game = ref(null)
const id = route.params.id

// Fetch game data from API
const fetchGame = async () => {
  try {
    const response = await fetch(`/games/${id}/`)
    if (!response.ok) {
      throw new Error('Failed to fetch game data')
    }
    game.value = await response.json()
  } catch (error) {
    console.error('Error loading game:', error)
  }
}

onMounted(() => {
  fetchGame()
})

definePageMeta({
  layout: false
})
</script>

<template>
  <div class="flex h-screen w-screen justify-start gap-10 pl-10 pt-10 box-border bg-ghostWhite">
    <div>
      <SideBar />
    </div>
    <div class="flex flex-col w-full gap-10">
      <NavBar />
      <div class="w-[95%]">
        <GameDescription
          v-if="game"
          :title="game.title"
          :rating="game.rating"
          :description="game.description"
          :players="game.players"
          :duration="game.duration"
          :difficulty="game.difficulty"
          :designer="game.designer"
          :theme="game.theme"
          :stock="game.stock"
          :image="game.image"
        />
        <div v-else class="text-center text-gray-500 mt-20">در حال بارگذاری...</div>
      </div>
    </div>
  </div>
</template>
