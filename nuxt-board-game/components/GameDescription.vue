<template>
  <div class="flex flex-row gap-8 h-[45rem] pt-3">
    <!-- Game Image Container -->
    <div
      class="relative w-64 h-full flex items-center justify-center overflow-hidden"
    >
      <div class="absolute bg-[#6DB7B275] w-[85%] h-full rounded-[80px]"></div>
      <div class="relative z-10">
        <img
          :src="image ? image : defaultImg"
          alt="Boardgame box"
          class="h-[90%] w-auto max-w-100 object-contain rounded-2xl"
        />
      </div>
    </div>

    <!-- Description Container -->
    <div class="flex-1 bg-white rounded-[80px] shadow-lg space-y-4">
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

      <div class="items-start flex flex-col gap-3 p-2">
        <div v-if="is_ai_description"
          class="flex-row flex items-center ml-5 gap-2 px-3 py-1 rounded-full text-sm font-medium text-white bg-gradient-to-r from-purple-600 to-blue-500 w-fit"
        >
          <!-- آیکون به عنوان SVG یا NuxtIcon -->
          <Icon size="18" name="ph:open-ai-logo"></Icon>
          <span>تولید شده با هوش  مصنوعی</span>
        </div>
        <!-- Description -->
        <p class="text-gray-500 leading-relaxed p-14 overflow-y-auto h-44">
          {{ description }}
        </p>
      </div>

      <!-- Game Info -->
      <div class="grid sm:grid-cols-3 gap-2 text-gray-500 p-14">
        <div class="flex items-center gap-2">
          <Icon name="material-symbols:group" class="text-gray-600 w-5 h-5" />
          <span>{{ toPersianDigits(max_players) }}-{{ toPersianDigits(min_players) }} نفره</span>
        </div>
        <div class="flex items-center gap-2">
          <Icon name="material-symbols:alarm" class="text-gray-600 w-5 h-5" />
          <span>{{ toPersianDigits(duration) }} دقیقه </span>
        </div>

        <div class="flex items-center gap-2">
          <Icon :name="difficultyIcon" class="text-gray-600 w-5 h-5" />
          <span>{{ translatedDifficulty }}</span>
        </div>

        <div class="flex items-center gap-2">
          <Icon
            name="material-symbols:swords-rounded"
            class="text-gray-600 w-5 h-5"
          />
          <span>
            {{
              translatedDomains.length
                ? translatedDomains.join(", ")
                : "بدون دسته‌بندی"
            }}
          </span>
        </div>
      </div>

      <hr class="border-2 border-ghostWhite" />

      <!-- Stock Info and Buttons -->
      <div class="flex justify-between items-center p-14 pt-0">
        <!-- Stock Display -->
        <div class="flex items-center text-gray-600 gap-2">
          <Icon name="material-symbols:inventory-2" class="w-5 h-5" />
          <span>تعداد نسخه موجود:</span>
          <template v-if="isEditing">
            <button @click="decrease" class="px-2 py-1 bg-gray-100 rounded">
              -
            </button>
            <span class="px-4">{{ toPersianDigits(editableCount) }}</span>
            <button @click="increase" class="px-2 py-1 bg-gray-100 rounded">
              +
            </button>
          </template>
          <template v-else>
            <span> {{ toPersianDigits(in_stock) }} از {{ toPersianDigits(count) }}</span>
          </template>
        </div>

        <!-- Action Buttons -->
        <div class="flex gap-4">
          <template v-if="!isEditing">
            <button
              class="border border-red-500 text-red-500 px-10 py-3 rounded-xl hover:bg-red-50"
              @click="emit('delete')"
            >
              حذف
            </button>
            <button
              class="bg-teal-600 hover:bg-teal-700 text-white px-10 py-3 rounded-xl"
              @click="enterEditMode"
            >
              ویرایش
            </button>
          </template>
          <template v-else>
            <button
              class="bg-teal-600 hover:bg-teal-700 text-white px-10 py-3 rounded-xl"
              @click="saveChanges"
            >
              ذخیره
            </button>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from "vue";
import { ElMessage } from "element-plus";
import defaultImg from "@/assets/images/default_img.png";

const emit = defineEmits(["delete", "save"]);

const props = defineProps({
  title: String,
  rating: Number,
  description: String,
  min_players: Number,
  max_players: Number,
  duration: Number,
  difficulty: String,
  count: Number,
  in_use: Number,
  image: String,
  domains: Array,
  in_stock: Number,
  is_ai_description: Boolean
});

const isEditing = ref(false);
const editableCount = ref(props.count);

watch(
  () => props.count,
  (newCount) => {
    editableCount.value = newCount;
  }
);

const enterEditMode = () => {
  isEditing.value = true;
};

const saveChanges = () => {
  if (editableCount.value < 1) {
    ElMessage.warning("تعداد نمی‌تواند کمتر از ۱ باشد.");
    return;
  }

  if (editableCount.value < props.in_use) {
    ElMessage.warning(
      `تعداد نمی‌تواند کمتر از نسخه‌های در حال استفاده (${props.in_use}) باشد.`
    );
    return;
  }

  emit("save", editableCount.value);
  isEditing.value = false;
};

const increase = () => {
  editableCount.value++;
};

const decrease = () => {
  const minRequired = Math.max(1, props.in_use);
  if (editableCount.value > minRequired) {
    editableCount.value--;
  } else {
    ElMessage.warning(`تعداد نمی‌تواند کمتر از ${minRequired} باشد.`);
  }
};

const domainTranslations = {
  "Abstract Games": "انتزاعی",
  "Children's Games": "کودکان",
  "Customizable Games": "قابل سفارشی‌سازی",
  "Family Games": "خانوادگی",
  "Party Games": "مهمانی",
  "Strategy Games": "استراتژیک",
  "Thematic Games": "موضوعی",
  Wargames: "جنگی",
};

const complexityTranslations = {
  easy: "آسان",
  medium: "متوسط",
  hard: "سخت",
};

const difficultyIconMap = {
  easy: "material-symbols:sentiment-satisfied",
  medium: "material-symbols:sentiment-neutral",
  hard: "material-symbols:sentiment-dissatisfied",
};

const translatedDomains = computed(() =>
  props.domains?.map((d) => domainTranslations[d] || d)
);

const translatedDifficulty = computed(
  () => complexityTranslations[props.difficulty] || props.difficulty
);

const difficultyIcon = computed(
  () =>
    difficultyIconMap[props.difficulty] || "material-symbols:sentiment-neutral"
);
</script>
