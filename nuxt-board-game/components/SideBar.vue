<template>
  <div class="sidebar bg-white px-8 relative z-10 overflow-y-visible overflow-x- rounded-3xl">
    <Icon
      class="top-10 right-[-10px] absolute text-[#2bafa0] cursor-pointer z-20"
      @click="handleCollapse"
      size="30"
      :name="
        isCollapse
          ? 'ion:ios-arrow-dropleft-circle'
          : 'ion:ios-arrow-dropright-circle'
      "
    ></Icon>
    <el-menu
      default-active="1"
      class="el-menu-vertical-demo"
      :collapse="isCollapse"
      menu-trigger="click"
      @open="handleOpen"
      @close="handleClose"
      popper-effect="light"

    >
      <div class="flex flex-nowrap justify-center items-center">
        <div class="mt-8 flex gap-3 text-black items-center">
          <div
            class="w-12 h-12 rounded-full overflow-hidden cursor-pointer border border-gray-300"
          >
            <el-image
              ref="profileImage"
              :src="profileSrc"
              fit="cover"
              class="w-full h-full"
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
          <div
            v-if="!isCollapse"
            class="flex flex-col justify-start items-start"
          >
            <h3 class="text-[#24222066] text-xs">مسئول کافه بردگیم</h3>
            <div
              v-if="!isCollapse"
              class="font-bold h-10 flex justify-center items-center text-[#242220]"
            >
              علی بکائی
            </div>
          </div>
        </div>
      </div>
      <div><el-divider></el-divider></div>
      <div class="gap-4 flex flex-col">
        <el-menu-item
          class="flex flex-row justify-start items-center gap-5 mt-10"
          route="/ddw"
          index="1"
        >
          <Icon size="30" name="ic:round-space-dashboard"></Icon>

          <div class="font-medium" v-show="!isCollapse">داشبورد اصلی</div>
        </el-menu-item>
        <el-menu-item
          class="flex flex-row justify-start items-center gap-5"
          route="/ddw"
          index="2"
        >
          <Icon size="30" name="tabler:chair-director"></Icon>

          <div class="font-medium" v-show="!isCollapse">میزها</div>
        </el-menu-item>
        <el-menu-item
          class="flex flex-row justify-start items-center gap-5"
          route="/ddw"
          index="3"
        >
          <Icon size="30" name="game-icons:rolling-dices"></Icon>

          <div class="font-medium" v-show="!isCollapse">بازی‌ها</div>
        </el-menu-item>
        <el-menu-item
          class="flex flex-row justify-start items-center gap-5"
          route="/ddw"
          index="4"
        >
          <Icon size="30" name="ic:sharp-fastfood"></Icon>

          <div class="font-medium" v-show="!isCollapse">منوی غذایی</div>
        </el-menu-item>
        <el-menu-item
          class="flex flex-row justify-start items-center gap-5"
          route="/ddw"
          index="5"
        >
          <Icon size="30" name="fluent:money-calculator-20-filled"></Icon>

          <div class="font-medium" v-show="!isCollapse">
            امور مالی و فاکتورینگ
          </div>
        </el-menu-item>
        <el-menu-item
          class="flex flex-row justify-start items-center gap-5"
          route="/ddw"
          index="6"
        >
          <Icon size="25" name="simple-icons:googleanalytics"></Icon>

          <div class="font-medium" v-show="!isCollapse">گزارش‌‌دهی و تحلیل</div>
        </el-menu-item>
        <el-menu-item
          class="flex flex-row justify-start items-center gap-5"
          route="/ddw"
          index="7"
        >
          <Icon size="30" name="material-symbols:settings-rounded"></Icon>

          <div class="font-medium" v-show="!isCollapse">تنظیمات</div>
        </el-menu-item>
      </div>
      <div ><el-divider></el-divider></div>

      <div class="flex flex-col justify-center items-center ">
        <img class="w-20" src="@\assets\images\logo.png"></img>
        <div class="text-[#282828C2] font-bold text-xl">بوردینو</div>
      </div>
      <!-- <el-menu-item
        @click="handleCollapse"
        class="fixed w-auto"
      >
        <Icon size="30" v-if="isCollapse" name="ion:ios-arrow-dropleft-circle"></Icon>
        <Icon size="30" v-if="isCollapse" name="ion:ios-arrow-dropleft-circle"></Icon>
      </el-menu-item> -->
    </el-menu>
  </div>
</template>

<script setup>
import { ref } from "vue";

const isCollapse = ref(true);
const handleCollapse = () => {
  if (isCollapse.value) {
    isCollapse.value = false;
  } else {
    isCollapse.value = true;
  }
};
const handleClose = () => {
  isCollapse.value = false;
};
</script>

<style scoped>
.sidebar {
  max-width: 270px;
  height: 100vh;
  color: white;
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
}
.is-active {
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
