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
          :description="game.game_detail.description?game.game_detail.description: game.ai_description"
          :is_ai_description="(game.game_detail.description == '' && !(game.ai_description === 'توضیحی یافت نشد.') ) ? true : false"
          :min_players="game.game_detail.min_players"
          :max_players="game.game_detail.max_players"
          :duration="game.game_detail.play_time_minutes"
          :difficulty="game.game_detail.complexity_average"
          :count="game.count"
          :in_use="game.in_use"
          :in_stock="Math.ceil(game.count - game.in_use)"
          :domains="game.game_detail.domains"
          :image="game.game_detail.image_url"
          @delete="deleteGame"
          @save="saveStock"
        />

        <div v-else class="text-center text-gray-500 mt-20">
          در حال بارگذاری...
        </div>
      </div>
    </div>
  </div>
</template>
<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";
import GameDescription from "@/components/GameDescription.vue";
import type { GameItemResponse } from "~/types/api";
import { ElMessage } from "element-plus";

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
import { useRouter } from "vue-router";
const router = useRouter();

const saveStock = async (newCount: number) => {
  try {
    const token = accessToken.value || localStorage.getItem("accessToken");

    if (!game.value) {
      ElMessage.error("بازی یافت نشد.");
      return;
    }

    const fullPayload = {
      ...game.value, // Copy all existing fields
      count: newCount, // Update only count
      game_detail: game.value.game_detail.id, // You must reference the foreign key ID, not nested object
    };

    const { error } = await useFetch(`${apiBase}games/${id}/`, {
      method: "PUT",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
      },
      body: fullPayload,
    });

    if (error.value) {
      console.error(error.value);
      ElMessage.error("ذخیره تعداد با خطا مواجه شد.");
    } else {
      ElMessage.success("تعداد با موفقیت به‌روزرسانی شد.");
      game.value.count = newCount;
    }
  } catch (err) {
    console.error("Unexpected error:", err);
    ElMessage.error("خطایی رخ داد.");
  }
};

const deleteGame = async () => {
  try {
    await ElMessageBox.confirm(
      "آیا از حذف این بازی مطمئن هستید؟",
      "تأیید حذف",
      {
        confirmButtonText: "بله",
        cancelButtonText: "انصراف",
        type: "warning",
      }
    );

    const token = accessToken.value || localStorage.getItem("accessToken");

    const { error } = await useFetch(`${apiBase}games/${id}/`, {
      method: "DELETE",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (error.value) {
      console.error("خطا در حذف بازی:", error.value);
      ElMessage.error("حذف بازی با خطا مواجه شد.");
    } else {
      ElMessage.success("بازی با موفقیت حذف شد.");
      router.push("/boardgames"); // 👈 Redirect to boardgames page
    }
  } catch (err) {
    if (err !== "cancel") {
      console.error("Unexpected error:", err);
      ElMessage.error("خطایی رخ داد.");
    }
    // else: user cancelled, do nothing
  }
};

onMounted(() => {
  fetchGame();
});

definePageMeta({
  layout: false,
});
</script>
<style>
.el-form-item__content {
  flex-direction: row-reverse !important;
}
</style>
