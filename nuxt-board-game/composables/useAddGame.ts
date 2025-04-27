import { ref } from "vue";
import { useFetch } from "#app";
import { useAuth } from "~/composables/useAuth";
import type { Boardgame } from "~/types/api";
import { useRuntimeConfig } from "#imports";

const isAddGameModalOpen = useState("is-add-game-modal-open", () => false);
function openAddGameModal() {
  isAddGameModalOpen.value = true;
}

function closeAddGameModal() {
  isAddGameModalOpen.value = false;
}
export function useAddGame() {
  const { accessToken } = useAuth();

  // داده‌های فرم
  const form = ref<Partial<Boardgame>>({
    name: "",
    min_players: 1,
    max_players: 4,
    complexity_average: "easy",
    owend_users: 0,
    domins: [],
    description: "",
    play_time_minutes: 15,
    year_published: 1900,
    rating_average: 0,
  });

  // فرمت کردن زمان پیشفرض
  function formatTime(minutes: number): string {
    if (minutes < 60) {
      return `${minutes} دقیقه`;
    }
    const hours = Math.floor(minutes / 60);
    const remainingMinutes = minutes % 60;
    if (remainingMinutes === 0) {
      return `${hours} ساعت`;
    }
    return `${hours} ساعت و ${remainingMinutes} دقیقه`;
  }

  // فرمت کردن آپشن دستی کاربر
  function createOptionLabel(query: string) {
    const num = parseInt(query, 10);
    if (!isNaN(num)) {
      return `${num} دقیقه`;
    }
    return query;
  }

  // گزینه‌های آماده
  const timeOptions = [
    1,
    5,
    10,
    15,
    30,
    45,
    60,
    ...Array.from({ length: 36 }, (_, i) => 75 + i * 15),
  ];

  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;
  // تابع جستجوی اتوکامپلیت
  const searchGames = async (queryString: string) => {
    if (!queryString) return [];

    const token = accessToken.value || localStorage.getItem("accessToken");

    const { data } = await useFetch<Boardgame[]>(
      `${apiBase}cafes/games/search/`,
      {
        method: "POST",
        body: { search: queryString },
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    return data.value ?? [];
  };

  // وقتی کاربر یک بازی رو انتخاب می‌کنه
  const onGameSelect = (item: Record<string, any>) => {
    const game = item as Boardgame;

    form.value.name = game.name;
    form.value.min_players = game.min_players;
    form.value.max_players = game.max_players;
    form.value.play_time_minutes = game.play_time_minutes;
    form.value.year_published = game.year_published;
    form.value.min_age = game.min_age;
    form.value.description = game.description;
    form.value.rating_average = game.rating_average;
    form.value.complexity_average = game.complexity_average;
    form.value.owend_users = game.owend_users;
    form.value.domins = game.domins;
  };

  async function saveNewGame() {
    try {
      const { data, error } = await useFetch("/api/boardgames", {
        method: "POST",
        body: form.value,
      });

      if (error.value) {
        console.error("خطا در ذخیره بازی:", error.value);
        throw new Error("مشکل در ذخیره سازی");
      }

      console.log("بازی با موفقیت ذخیره شد:", data.value);

      // بعد از ذخیره، فرم را ریست کن
      form.value = {
        name: "",
        min_players: 1,
        max_players: 4,
        complexity_average: "easy",
        owend_users: 0,
        domins: [],
        description: "",
        play_time_minutes: 15,
        year_published: 1900,
        rating_average: 0,
      };

      // مودال رو ببند
      isAddGameModalOpen.value = false;

      return data.value;
    } catch (err) {
      console.error("خطای کلی:", err);
      throw err;
    }
  }

  // ژانرهای پیش‌فرض (برای el-select ژانرها)
  const genres = ["استراتژیک", "مهمانی", "کارت", "فکری", "خانوادگی", "کودک"];

  return {
    form,
    timeOptions,
    genres,
    isAddGameModalOpen,
    searchGames,
    onGameSelect,
    saveNewGame,
    createOptionLabel,
    formatTime,
    openAddGameModal,
    closeAddGameModal
  };
}
