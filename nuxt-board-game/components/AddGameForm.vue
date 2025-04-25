<template>
  <el-form>
    <div class="flex gap-5">
      <div>
        <el-autocomplete
          v-model="form.name"
          :fetch-suggestions="searchGames"
          value-key="name"
          placeholder="نام بازی را وارد کنید"
          @select="handleSelect"
          class="w-full"
        />
        <el-input v-model="form.play_time_minutes" placeholder=""></el-input>
      </div>
      <div>
        <el-input v-model="form.min_players" placeholder=""></el-input>
        <el-input v-model="form.max_players" placeholder=""></el-input>
        <el-input v-model="form.year_published" placeholder=""></el-input>
        <el-input v-model="" placeholder=""></el-input>
        <el-input v-model="" placeholder=""></el-input>
        <el-input v-model="" placeholder=""></el-input>
        <el-input v-model="" placeholder=""></el-input>
      </div>
    </div>
  </el-form>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useFetch } from '#app'
import type { Boardgame } from '~/types/api'
import { useRuntimeConfig } from '#imports'

// API Base
const config = useRuntimeConfig()
const apiBase = config.public.apiBase

// داده‌های فرم
const form = ref<Partial<Boardgame>>({
  name: '',
  min_players: 0,
  max_players: 0,
  play_time_minutes: 0,
})

// بازی انتخاب‌شده
const selectedGame = ref<Boardgame | null>(null)

// پیشنهاد‌های اتوکامپلیت
const suggestions = ref<Boardgame[]>([])

// تابع جستجوی اتوکامپلیت
const searchGames = async (queryString: string, cb: (suggestions: Boardgame[]) => void) => {
  if (!queryString.trim()) {
    cb([])
    return
  }

  try {
    const { data, error } = await useFetch<Boardgame[]>(`${apiBase}games/search/?q=${queryString}`)

    if (error.value) {
      console.error('خطا در جستجوی بازی‌ها:', error.value)
      cb([])
      return
    }

    suggestions.value = data.value || []
    cb(suggestions.value)
  } catch (err) {
    console.error('خطای شبکه:', err)
    cb([])
  }
}

// زمانی که کاربر یکی از نتایج را انتخاب می‌کند
const handleSelect = (game: Boardgame) => {
  selectedGame.value = game

  // پر کردن فرم به‌صورت خودکار
  form.value = {
    name: game.name,
    min_players: game.min_players,
    max_players: game.max_players,
    play_time_minutes: game.play_time_minutes,
    // می‌تونی فیلدهای دیگه مثل year_published یا description هم اضافه کنی
  }
}
</script>


<style></style>
