<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";
import GameDescription from "@/components/GameDescription.vue";
import type { GameItemResponse } from "~/types/api";

const route = useRoute();
const game = ref<GameItemResponse | null>();
const id = route.params.id;

const { accessToken, user } = useAuth();

const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

// Fetch game data from API
const fetchGame = async () => {
  try {
    const token = accessToken.value || localStorage.getItem("accessToken");
    const { data, error } = await useFetch<GameItemResponse>(
      `${apiBase}games/${id}`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    game.value = data.value;
  } catch (error) {
    console.error("Error loading game:", error);
  }
};

onMounted(() => {
  fetchGame();
});

definePageMeta({
  layout: false,
});
</script>

<template>
  <div
    class="flex h-screen w-screen justify-start gap-10 pl-10 pt-10 box-border bg-ghostWhite"
  >
    <div>
      <SideBar />
    </div>
    <div class="flex flex-col w-full gap-10">
      <NavBar />
      <div class="w-[95%]">
        <GameDescription
          v-if="game"
          :title="game.game_detail.name"
          :rating="game.game_detail.rating_average"
          :description="game.game_detail.description"
          :min_players="game.game_detail.min_players"
          :max_players="game.game_detail.max_players"
          :duration="game.game_detail.play_time_minutes"
          :difficulty="game.game_detail.complexity_average"
          :count="game.count"
          :domains="game.game_detail.domains"
        />
        <div v-else class="text-center text-gray-500 mt-20">
          در حال بارگذاری...
        </div>
      </div>
    </div>
  </div>
</template>
