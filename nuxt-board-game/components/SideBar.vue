<template>
  <div
    class="sidebar bg-white relative z-10 overflow-y-visible overflow-x-visible rounded-3xl flex flex-col justify-between transition-all duration-300 ease-in-out"
    :class="{ 'sidebar-collapsed': isCollapse, 'px-8': !isCollapse, 'px-3': isCollapse }"
  >
    <!-- آیکن جمع/باز کردن -->
    <Icon
      class="top-10 right-[-10px] absolute text-[#2bafa0] cursor-pointer z-30 transition-transform duration-300 ease-in-out"
      @click="handleCollapse"
      size="30"
      :name="
        isCollapse
          ? 'iconamoon:arrow-left-6-circle-fill'
          : 'iconamoon:arrow-right-6-circle-fill'
      "
    />

    <!-- بخش پروفایل کاربر -->
    <div class="mt-8 flex gap-5 text-black items-center" :class="isCollapse ? 'justify-center' : 'justify-center'">
      <div
        class="w-12 h-12 rounded-full overflow-hidden cursor-pointer border border-gray-300 flex-shrink-0"
      >
        <el-image
          ref="profileImage"
          :src="'/images/default-avatar.png'"
          fit="cover"
          class="w-full h-full !bg-primary"
        >
          <template #error>
            <div
              class="w-full h-full bg-gray-200 flex items-center justify-center text-gray-500 text-sm"
            >
              N/A
            </div>
          </template>
        </el-image>
      </div>
      <Transition name="fade-slide" mode="out-in">
        <div v-if="!isCollapse" class="flex flex-col justify-start items-start min-w-0">
          <h3 class="text-[#24222066] text-xs">{{ user.role }}</h3>
          <div
            class="font-bold h-10 flex justify-center items-center text-[#242220] truncate w-full"
          >
            {{ user.first_name + " " + user.last_name }}
          </div>
        </div>
      </Transition>
    </div>
    <div class="bg-ghostWhite border-ghostWhite border h-1" :class="isCollapse ? '-mx-4' : '-mx-8'"></div>

    <!-- بخش وسط منو -->
    <el-menu
      router
      :default-active="activeIndex"
      class="el-menu-vertical-demo flex flex-col gap-4 mt-10"
      :collapse="isCollapse"
      menu-trigger="click"
      @open="handleOpen"
      @close="handleClose"
      popper-effect="light"
    >
      <div class="gap-6 flex flex-col">
        <el-menu-item
          class="flex flex-row items-center gap-5 transition-all duration-200 ease-in-out"
          :class="isCollapse ? 'justify-center' : 'justify-start'"
          route="/tables"
          index="1"
        >
          <Icon size="30" name="tabler:chair-director" class="flex-shrink-0" />
          <Transition name="fade-slide" mode="out-in">
            <div class="font-medium whitespace-nowrap" v-if="!isCollapse">میزها</div>
          </Transition>
        </el-menu-item>

        <el-menu-item
          class="flex flex-row items-center gap-5 transition-all duration-200 ease-in-out"
          :class="isCollapse ? 'justify-center' : 'justify-start'"
          route="/management"
          index="2"
        >
          <Icon size="30" name="material-symbols-light:table-edit-rounded" class="flex-shrink-0" />
          <Transition name="fade-slide" mode="out-in">
            <div class="font-medium whitespace-nowrap" v-if="!isCollapse">مدیریت میزها</div>
          </Transition>
        </el-menu-item>

        <el-menu-item
          class="flex flex-row items-center gap-5 transition-all duration-200 ease-in-out"
          :class="isCollapse ? 'justify-center' : 'justify-start'"
          route="/boardgames"
          index="3"
        >
          <Icon size="30" name="game-icons:rolling-dices" class="flex-shrink-0" />
          <Transition name="fade-slide" mode="out-in">
            <div class="font-medium whitespace-nowrap" v-if="!isCollapse">بازی‌ها</div>
          </Transition>
        </el-menu-item>

        <el-menu-item
          class="flex flex-row items-center gap-5 transition-all duration-200 ease-in-out"
          :class="isCollapse ? 'justify-center' : 'justify-start'"
          route="/report"
          index="4"
        >
          <Icon size="22" name="simple-icons:googleanalytics" class="flex-shrink-0" />
          <Transition name="fade-slide" mode="out-in">
            <div class="font-medium whitespace-nowrap" v-if="!isCollapse">گزارش‌‌دهی و تحلیل</div>
          </Transition>
        </el-menu-item>

        <el-menu-item
          class="flex flex-row items-center gap-5 transition-all duration-200 ease-in-out"
          :class="isCollapse ? 'justify-center' : 'justify-start'"
          route="/settings"
          index="5"
        >
          <Icon size="30" name="material-symbols:settings-rounded" class="flex-shrink-0" />
          <Transition name="fade-slide" mode="out-in">
            <div class="font-medium whitespace-nowrap" v-if="!isCollapse">تنظیمات</div>
          </Transition>
        </el-menu-item>
      </div>
    </el-menu>
    <div class="bg-ghostWhite border-ghostWhite border h-1" :class="isCollapse ? '-mx-4' : '-mx-8'"></div>

    <!-- لوگو پایین -->
    <div class="flex flex-col justify-center items-center mb-8">
      <img class="w-20 transition-all duration-300 ease-in-out" src="@/assets/images/logo.png" />
      <Transition name="fade-slide" mode="out-in">
        <div class="text-[#282828C2] font-bold text-xl" >بوردینو</div>
      </Transition>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import { useRoute } from "vue-router";

const route = useRoute();
const { user } = useAuth();

const isCollapse = ref(true);

const activeIndex = computed(() => {
  const path = route.path;
  if (path.startsWith("/tables")) return "1";
  if (path.startsWith("/management")) return "2";
  if (path.startsWith("/boardgames")) return "3";
  if (path.startsWith("/report")) return "4";
  if (path.startsWith("/settings")) return "5";

  return "1";
});

const handleCollapse = () => {
  isCollapse.value = !isCollapse.value;
};

const handleOpen = () => {
  // اختیاری: می‌تونید این رو خالی بذارید یا منطق خاصی اضافه کنید
};

const handleClose = () => {
  // حذف کردم چون باعث تداخل با انیمیشن می‌شد
};
</script>

<style scoped>
.sidebar {
  max-width: 270px;
  min-width: 270px;
  height: 91vh;
  color: white;
}

.sidebar-collapsed {
  max-width: 90px;
  min-width: 90px;
}

/* انیمیشن برای متن‌ها */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.2s ease-in-out;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateX(-10px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateX(-10px);
}

.fade-slide-enter-to,
.fade-slide-leave-from {
  opacity: 1;
  transform: translateX(0);
}

.el-menu-vertical-demo {
  border-right-width: 0 !important;
  background-color: inherit !important;
}

.custom-popper .el-menu--popup {
  display: none !important;
}

.el-sub-menu__icon-arrow {
  display: inline-block !important;
}

.el-menu-item:hover {
  background-color: rgb(195, 231, 228);
  border-radius: 1rem;
}

.el-menu-item {
  color: rgba(132, 131, 130, 1);
  background-color: rgba(248, 248, 255, 1);
  border-radius: 1rem;
  overflow: hidden;
}

.is-active {
  background-image: linear-gradient(
    0deg,
    hsl(176deg 71% 81%) 0%,
    hsl(176deg 49% 71%) 20%,
    hsl(176deg, 43%, 67%) 40%,
    hsl(176deg 43% 67%) 60%,
    hsl(176deg 51% 70%) 80%,
    hsl(175deg 73% 79%) 100%
  );
  text-align: center;
  text-transform: uppercase;
  transition: 0.5s;
  background-size: 200% auto;
  color: white;
  box-shadow: 0 0 20px #eee;
  background-color: rgba(34, 232, 219, 0.82);
  color: rgba(75, 75, 75, 1) !important;
  border-radius: 1rem;
}
</style>