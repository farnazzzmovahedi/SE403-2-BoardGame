import { ref } from "vue";
import { useFetch } from "#app";
import { useAuth } from "~/composables/useAuth";
import type { Boardgame } from "~/types/api";
import { useRuntimeConfig } from "#imports";

// ❗ متغیرهای مشترک باید خارج از تابع باشن
const count = ref(1);

const form = ref<Partial<Boardgame>>({
  name: "",
  min_players: 1,
  max_players: 4,
  complexity_average: "easy",
  owend_users: 0,
  domins: "",
  description: "",
  play_time_minutes: 15,
  year_published: "1900",
  rating_average: 0,
  mechanics: "",
  bgg_rank: 0,
  min_age: 0,
  users_rated: 0,
});



export const useAddGame = () => {
  const isAddGameModalOpen = useState("is-add-game-modal-open", () => false);
  function openAddGameModal() {
    isAddGameModalOpen.value = true;
  }
  
  function closeAddGameModal() {
    isAddGameModalOpen.value = false;
  }
  

  const { accessToken, user } = useAuth();
  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;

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

  // ساخت لیبل برای آپشن دستی
  function createOptionLabel(query: string) {
    const num = parseInt(query, 10);
    if (!isNaN(num)) {
      return `${num} دقیقه`;
    }
    return query;
  }

  // گزینه‌های زمان بازی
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

  // جستجوی بازی‌ها
  const searchGames = async (queryString: string) => {
    if (!queryString) return [];

    const token = accessToken.value || localStorage.getItem("accessToken");

    const { data } = await useFetch<Boardgame[]>(
      `${apiBase}games/?search=${queryString}`,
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

  // وقتی بازی انتخاب میشه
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

  // ذخیره بازی جدید
  async function saveNewGame() {
    const token = accessToken.value || localStorage.getItem("accessToken");

    try {
      const { data, error } = await useFetch(
        `${apiBase}cafes/${user.value?.cafe?.cafe_id}/games/add-new/`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
          },
          body: {
            cafe: user.value?.cafe?.cafe_id,
            game: form.value,
            count: count.value,
          },
        }
      );

      if (error.value) {
        ElMessage.error("مشکل در ذخیره سازی");
        throw new Error("مشکل در ذخیره سازی");
      }

      ElMessage.success("بازی با موفقیت اضافه شد");

      // ریست کردن فرم و شمارنده
      form.value = {
        name: "",
        min_players: 1,
        max_players: 4,
        complexity_average: "easy",
        owend_users: 0,
        domins: "",
        description: "",
        play_time_minutes: 15,
        year_published: "1900",
        rating_average: 0,
        mechanics: "",
        bgg_rank: 0,
        min_age: 0,
        users_rated: 0,
      };
      count.value = 1;
      isAddGameModalOpen.value = false;

      return data.value;
    } catch (err) {
      console.error("خطای کلی:", err);
      throw err;
    }
  }

  // ژانرها
  const genres = [
    "Strategy Games",
    "Thematic Games",
    "Wargames",
    "Family Games",
    "Customizable Games",
    "Abstract Games",
    "Party Games",
    "Children's Games",
  ];

  return {
    form,
    count,
    timeOptions,
    genres,
    isAddGameModalOpen,
    searchGames,
    onGameSelect,
    saveNewGame,
    createOptionLabel,
    formatTime,
    openAddGameModal,
    closeAddGameModal,
  };
};
