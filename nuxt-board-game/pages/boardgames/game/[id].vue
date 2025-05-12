<template>
<div
    class="flex h-screen w-screen justify-start gap-10 pl-10 pt-10 box-border bg-ghostWhite"
  >
    <div>
      <SideBar></SideBar>
    </div>
    <div class="flex flex-col w-full gap-10">
      <NavBar></NavBar>
        <div class="w-[95%]">
  <GameDescription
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
  /></div>
      </div>
  </div>
</template>

<script setup>
import GameDescription from '@/components/GameDescription.vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const id = route.params.id

// Ideally fetch from API or define dummy data
const games = [
  {
    id: '1',
    title: 'ارباب حلقه‌ها',
    rating: 4.2,
    description: 'توضیح در مورد بازی...',
    players: '۲-۶ نفر',
    duration: '۴ ساعت',
    difficulty: 'دشوار',
    designer: 'علی بکایی',
    theme: 'حماسی',
    stock: 3,
    image: 'wingspan.png',
  },
  {
    id: '2',
    title: 'wingspan',
    rating: 5,
    description: 'لورم ایپسوم متن ساختگی با تولید سادگی نامفهوم از صنعت چاپ، و با استفاده از طراحان گرافیک است، چاپگرها و متون بلکه روزنامه و مجله در ستون و سطرآنچنان که لازم است.',
    players: '۲-۶ نفر',
    duration: '۴ ساعت',
    difficulty: 'دشوار',
    designer: 'علی بکایی',
    theme: 'حماسی',
    stock: 10,
    image: 'wingspan.png',
  }
  // Add more game objects if needed
]

const game = games.find((g) => g.id === id) || {}

definePageMeta({
  layout: false // disables the default layout
})
</script>
