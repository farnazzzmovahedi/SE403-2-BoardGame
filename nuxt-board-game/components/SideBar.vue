<template>
  <div class="sidebar bg-white px-8">
    <el-menu
      default-active="2"
      class="el-menu-vertical-demo"
      :collapse="isCollapse"
      menu-trigger="click"
      @open="handleOpen"
      @close="handleClose"
      popper-effect="light"
      :showTimeout="0"
      :hideTimeout="0"
    >
      <div class="flex flex-nowrap justify-between items-center">
        <el-menu-item class="mt-8 flex gap-3">
          <Icon name="material-symbols:circle"></Icon>
          <div class="flex flex-col">
            <div class="h-10 flex justify-center items-center">
              مسئول کافه بردگیم
            </div>
            <div
              v-if="!isCollapse"
              class="font-bold h-10 flex justify-center items-center"
            >
              علی بکائی
            </div>
          </div>
        </el-menu-item>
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
      <div v-if="isCollapse"><el-divider></el-divider></div>

      <div v-else-if="isCollapse"><el-divider></el-divider></div>

      <el-menu-item
        @click="handleCollapse"
        :class="[
          'bottom-0 fixed mb-5',
          { 'w-[253px]': !isCollapse, 'w-[64px]': isCollapse },
        ]"
      >
        <el-icon v-if="!isCollapse"><DArrowLeft /></el-icon>
        <el-icon v-if="isCollapse"><DArrowRight /></el-icon>
        <span>Collapse Sidebar</span>
      </el-menu-item>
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
  background-color: rgb(154, 251, 244);
  border-radius: 1rem;
}
.el-menu-item {
  color: rgba(132, 131, 130, 1);
  background-color: rgba(248, 248, 255, 1);
  border-radius: 1rem;

}

.is-active {
  background-image: linear-gradient(
    to right,
    #4cb8c4 0%,
    #3cd3ad 51%,
    #4cb8c4 100%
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
