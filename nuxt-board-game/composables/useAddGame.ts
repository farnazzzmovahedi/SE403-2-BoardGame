import { ref } from "vue";
import { useFetch } from "#app";
import { useAuth } from "~/composables/useAuth";
import type { Boardgame } from "~/types/api";
import { useRuntimeConfig } from "#imports";
import { watch } from "vue";

// ...


// ❗ متغیرهای مشترک باید خارج از تابع باشن
const count = ref(1);

const form = ref<Partial<Boardgame>>({
  name: "",
  min_players: 1,
  max_players: 4,
  complexity_average: "easy",
  owned_users: 0,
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
watch(() => form.value.year_published, (newVal) => {
  if (!newVal) return;

  if (Object.prototype.toString.call(newVal) === '[object Date]') {
    form.value.year_published = (newVal as Date).getFullYear().toString();
  } else if (typeof newVal === 'string') {
    form.value.year_published = newVal.slice(0, 4);
  }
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

    const { data, error } = await useFetch<Boardgame[]>(
      `${apiBase}games/?search=${queryString}`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (error.value) {
      console.error("Fetch error:", error.value);
      return [];
    }

    // دیتا رو اینجا تبدیل می‌کنیم
    return (data.value ?? []).map((game) => ({
      value: game.name, // چیزی که تو ساجست نشون میده
      game: game, // خود بازی رو هم نگه میداریم برای استفاده بعدی
    }));
  };
  const querySearchAsync = async (
    queryString: string,
    cb: (arg: any) => void
  ) => {
    const suggestions = await searchGames(queryString);
    cb(suggestions);
  };

  const handleInput = (val: string) => {
    console.log('کاربر در حال تایپ:', val);
    form.value.name = val;
  };
  
  const handleSelect = (item: Record<string, any>) => {
    const selectedGame = item.game as Boardgame;
    
    form.value = {
      game_id: selectedGame.game_id,
      name: selectedGame.name,
      year_published: selectedGame.year_published?.toString() ?? '',
      min_players: selectedGame.min_players,
      max_players: selectedGame.max_players,
      play_time_minutes: selectedGame.play_time_minutes,
      min_age: selectedGame.min_age,
      users_rated: selectedGame.users_rated,
      rating_average: selectedGame.rating_average,
      bgg_rank: selectedGame.bgg_rank,
      complexity_average: selectedGame.complexity_average,
      owned_users: selectedGame.owned_users,
      mechanics: selectedGame.mechanics,
      domins: selectedGame.domins, // ❗ دامنه (domain) که تو فرم به اشتباه نوشته بودی domins
      description: selectedGame.description,
    };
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
    saveNewGame,
    createOptionLabel,
    formatTime,
    openAddGameModal,
    closeAddGameModal,
    querySearchAsync,
    handleSelect,
    handleInput
  };
};
