<template>
  <div class="flex flex-row gap-8 h-[41rem] pt-3">
    <!-- Game Image Container -->
    <div
      class="relative w-64 h-full flex items-center justify-center overflow-hidden"
    >
      <!--<div class="absolute inset-0 rounded-[80px] z-0"></div>-->
      <div class="absolute bg-[#6DB7B275] w-[85%] h-full rounded-[80px]"></div>
      <div class="relative z-10">
        <img
          src="@/assets/images/wingspan.png"
          alt="Boardgame box"
          class="h-[90%] w-auto max-w-100 object-contain"
        />
      </div>
    </div>

    <!-- Description Container -->
    <div
      class="flex-1 bg-white rounded-[80px] shadow-lg space-y-4 overflow-y-auto"
    >
      <!-- Title and Rating -->
      <div
        class="flex items-center justify-between text-2xl text-gray-500 font-semibold p-14"
      >
        <h1>{{ title }}</h1>
        <div class="flex items-center justify-between text-gray-400">
          <span class="ml-1">{{ rating.toLocaleString("fa-IR") }}</span>
          <RatingStar :rating="rating" />
        </div>
      </div>

      <hr class="border-2 border-ghostWhite" />

      <!-- Description -->
      <p class="text-gray-500 leading-relaxed p-14">
        {{ description }}
      </p>

      <!-- Game Info -->
      <div class="grid sm:grid-cols-3 gap-2 text-gray-500 p-14">
        <div class="flex items-center">
          <Icon name="material-symbols:group" class="text-gray-600 w-5 h-5" />
          <span>{{ min_players }}</span> - <span>{{ max_players }}</span>
          <span> نفره </span>
        </div>
        <div class="flex items-center">
          <Icon name="material-symbols:alarm" class="text-gray-600 w-5 h-5" />
          <span>{{ duration }}</span>
        </div>
        <div class="flex items-center">
          <Icon name="ion:sad-sharp" class="text-gray-600 w-5 h-5" />
          <span>{{ difficulty }}</span>
        </div>
        <div class="flex items-center">
          <Icon
            name="material-symbols:swords-rounded"
            class="text-gray-600 w-5 h-5"
          />
          <span>
            {{ domains && domains.length ? domains.join(', ') : 'No Data' }}
          </span>
        </div>
      </div>

      <hr class="border-2 border-ghostWhite" />

      <!-- Stock Info and Buttons -->
      <div class="flex justify-between items-center p-14 pt-0">
        <div class="flex items-center text-gray-600 gap-2">
          <Icon name="material-symbols:inventory-2" class="w-5 h-5" />
          <span>تعداد نسخه موجود: {{ count }}</span>
        </div>
        <div class="flex gap-4">
          <button
            class="border border-red-500 text-red-500 px-10 py-3 rounded-xl hover:bg-red-50"
            @click="emit('delete')"
          >
            حذف
          </button>
          <button
            class="bg-teal-600 hover:bg-teal-700 text-white px-10 py-3 rounded-xl"
          >
            ویرایش
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
const emit = defineEmits(["delete"]);

const route = useRoute();
const router = useRouter();

const props = defineProps({
  title: String,
  rating: Number,
  description: String,
  min_players: Number,
  max_players: Number,
  duration: Number,
  difficulty: String,
  count: Number,
  image: String,
  domains: Array,
});

// DELETE function
const deleteGame = async () => {
  try {
    const gameId = route.params.id; // Gets `id` from URL
    const response = await fetch(`http://localhost:8000/api/games/${gameId}/`, {
      method: 'DELETE',
    });

    if (response.status === 204) {
      alert('بازی با موفقیت حذف شد.');
      router.push("/boardgames"); // Redirect after delete
    } else {
      const error = await response.text();
      console.error("Failed to delete game:", error);
      alert("حذف بازی با مشکل مواجه شد.");
    }
  } catch (err) {
    console.error("Error during delete:", err);
    alert("خطا در ارتباط با سرور.");
  }
};
</script>
