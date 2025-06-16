import { ref } from "vue";
import { useFetch } from "#app";
import { useAuth } from "~/composables/useAuth";
import type { Boardgame } from "~/types/api";
import { useRuntimeConfig } from "#imports";
import { watch } from "vue";



const gameNames = ref<string[]>([]); // لیست فقط نام بازی‌ها برای چک کردن شباهت
const isReadonly = ref(false);
// ❗ متغیرهای مشترک باید خارج از تابع باشن
const count = ref(1);

const form = ref<Partial<Boardgame>>({
  name: "",
  min_players: 1,
  max_players: 4,
  complexity_average: "easy",
  owned_users: 0,
  domains: [],
  description: "",
  play_time_minutes: 15,
  year_published: "1900",
  rating_average: 0,
  mechanics: [],
  bgg_rank: 0,
  min_age: 0,
  users_rated: 0,
  image_file: null
});

watch(
  () => form.value.domains,
  (newVal) => {
    console.log("آرایه ژانرها:", newVal); // ببینید مقدار آرایه بعد از انتخاب‌ها چطور میشه
  }
);

watch(
  () => form.value.year_published,
  (newVal) => {
    if (!newVal) return;

    if (Object.prototype.toString.call(newVal) === "[object Date]") {
      form.value.year_published = (newVal as Date).getFullYear().toString();
    } else if (typeof newVal === "string") {
      form.value.year_published = newVal.slice(0, 4);
    }
  }
);




export const useAddGame = () => {
  
  const { accessToken, user } = useAuth();
  
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;
watch(
  () => form.value.name,
  async (newName) => {
    const trimmedName = newName?.trim();
    if (!trimmedName) return;

    const token = accessToken.value || localStorage.getItem("accessToken");
    const { data, error } = await useFetch<Boardgame[]>(
      `${apiBase}games-catalog/?search=${trimmedName}`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    const found = (data.value ?? []).find(
      (game) => game.name.toLowerCase() === trimmedName.toLowerCase()
    );

    if (found) {
      form.value = {
        game_id: found.game_id,
        name: found.name,
        year_published: found.year_published?.toString() ?? "",
        min_players: found.min_players,
        max_players: found.max_players,
        play_time_minutes: found.play_time_minutes,
        min_age: found.min_age,
        users_rated: found.users_rated,
        rating_average: found.rating_average,
        bgg_rank: found.bgg_rank,
        complexity_average: found.complexity_average,
        owned_users: found.owned_users,
        mechanics: found.mechanics,
        domains: found.domains,
        description: found.description,
      };
      isReadonly.value = true;
    } else {
      isReadonly.value = false;
    }
  },
  { immediate: false }
);
  const isAddGameModalOpen = useState("is-add-game-modal-open", () => false);
  function openAddGameModal() {
    isAddGameModalOpen.value = true;
  }

  function closeAddGameModal() {
    isAddGameModalOpen.value = false;
  }

// اضافه کردن به بخش متغیرهای مشترک (خارج از تابع useAddGame)
const fileList = ref([]);

// اضافه کردن به داخل تابع useAddGame
const handleUploadChange = (file, fileListParam) => {
  // بررسی نوع فایل
  const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png'];
  if (!allowedTypes.includes(file.raw.type)) {
    ElMessage.error('فقط فایل‌های JPG و PNG مجاز هستند');
    return false;
  }

  // بررسی حجم فایل (500 کیلوبایت = 500 * 1024 بایت)
  const maxSize = 500 * 1024;
  if (file.raw.size > maxSize) {
    ElMessage.error('حجم فایل باید کمتر از 500 کیلوبایت باشد');
    return false;
  }

  // آپدیت کردن لیست فایل‌ها
  fileList.value = fileListParam;
  
  // ذخیره فایل در فرم (به عنوان فیلد game)
  form.value.image_file = file.raw;

  console.log('فایل انتخاب شد:', file.name);
  ElMessage.success('فایل با موفقیت انتخاب شد');
};

const handleUploadRemove = (file, fileListParam) => {
  // آپدیت کردن لیست فایل‌ها
  fileList.value = fileListParam;
  
  // حذف فایل از فرم
  form.value.image_file = null;

  console.log('فایل حذف شد:', file.name);
  ElMessage.info('فایل حذف شد');
};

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
      `${apiBase}games-catalog/?search=${queryString}`,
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

    gameNames.value = (data.value ?? []).map((game) => game.name);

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
    form.value.name = val;
    isReadonly.value = gameNames.value.includes(val.trim());
    
  };

  const handleSelect = (item: Record<string, any>) => {
    const selectedGame = item.game as Boardgame;

    form.value = {
      game_id: selectedGame.game_id,
      name: selectedGame.name,
      year_published: selectedGame.year_published?.toString() ?? "",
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
      domains: selectedGame.domains,
      description: selectedGame.description,
    };
    if (!gameNames.value.includes(selectedGame.name)) {
      gameNames.value.push(selectedGame.name);
      
    }
  };

// ذخیره بازی جدید
async function saveNewGame() {
  const token = accessToken.value || localStorage.getItem("accessToken");

  try {
    const { data, error } = await useFetch(
      `${apiBase}games/`,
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
      owned_users: 0,
      domains: [],
      description: "",
      play_time_minutes: 15,
      year_published: "1900",
      rating_average: 0,
      mechanics: [],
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
    "استراتژیک",
    "داستان‌محور",
    "جنگی",
    "خانوادگی",
    "قابل‌سفارشی‌سازی",
    "انتزاعی",
    "مهمانی",
    "کودکان",
  ];

return {
  form,
  count,
  timeOptions,
  genres,
  isAddGameModalOpen,
  isReadonly,
  fileList,                // اضافه کنید
  handleUploadChange,      // اضافه کنید  
  handleUploadRemove,      // اضافه کنید
  searchGames,
  saveNewGame,
  createOptionLabel,
  formatTime,
  openAddGameModal,
  closeAddGameModal,
  querySearchAsync,
  handleSelect,
  handleInput,
};
};
