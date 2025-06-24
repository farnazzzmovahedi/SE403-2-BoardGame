<template>
  <div class="relative w-60 max-w-xs flex justify-center">
    <!-- Blue circle behind the white card -->
    <div
      class="absolute -top-20 w-52 h-52 bg-[#6DB7B275] rounded-full z-0"
    ></div>

    <!-- Card -->
    <div
      class="bg-white rounded-3xl shadow-md pt-20 pb-6 px-5 z-10 flex flex-col items-center w-full h-full"
    >
      <!-- Image in front of the card -->
      <img
        :src="image ? image : defaultImg"
        alt="box image"
        class="absolute -top-12 max-w-[135px] max-h-[135px]  object-contain z-20 rounded-2xl"
      />

      <!-- Title -->
      <h2
        dir="ltr"
        class="text-lg font-semibold text-center text-gray-800 mb-2 mt-4 truncate w-full"
      >
        {{ title }}
      </h2>

      <!-- Info -->
      <div
        class="flex justify-center gap-10 text-sm text-gray-600 w-full px-4 mb-4"
      >
        <div class="flex items-center gap-1 whitespace-nowrap">
          <Icon name="material-symbols:group" class="text-gray-500 w-5 h-5" />
          <span>{{ toPersianDigits(players[0]) }} تا {{ toPersianDigits(players[2]) }} نفر</span>
        </div>
        <div class="flex items-center gap-1 whitespace-nowrap">
          <Icon name="material-symbols:alarm" class="text-gray-500 w-5 h-5" />
          <span>{{ toPersianDigits(duration) }} ساعت</span>
        </div>
      </div>

      <!-- Buttons -->
      <div class="flex gap-4 w-full justify-center">
        <button
          @click="goToDetail"
          class="px-4 py-1 bg-teal-600 text-white rounded-xl hover:bg-teal-700 w-24"
        >
          توضیحات
        </button>
        <!--<button
          class="px-4 py-1 border border-teal-500 text-teal-500 rounded-xl hover:bg-teal-100 w-24"
        >
          ویرایش
        </button> -->
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";
import defaultImg from "@/assets/images/default_img.png";

const router = useRouter();

// Props
const props = defineProps({
  id: Number,
  image: String,
  title: String,
  players: String,
  duration: Number,
  domains: Array,
});

// Navigation method
const goToDetail = () => {
  if (props.id) {
    router.push(`/boardgames/game/${props.id}`);
  } else {
    console.warn("No ID provided for navigation");
  }
};
</script>
