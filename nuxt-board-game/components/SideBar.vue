<template>
  <div class="sidebar bg-[#f8f8ff]">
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
        <el-menu-item class="overflow-hidden gap-2">
          <el-icon class="mb-1">
            <a href="/" class="router-link-active w-full h-full">
              <img
                alt="Logo"
                src="data:image/svg+xml,%3c?xml%20version='1.0'%20encoding='UTF-8'?%3e%3csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%20125.68%20125.68'%3e%3cg%20fill='%23fff'%3e%3crect%20width='25.14'%20height='25.14'/%3e%3crect%20y='50.27'%20width='25.14'%20height='25.14'/%3e%3crect%20y='100.54'%20width='25.14'%20height='25.14'/%3e%3crect%20x='50.27'%20width='25.14'%20height='25.14'/%3e%3crect%20x='100.54'%20width='25.14'%20height='25.14'/%3e%3crect%20x='50.27'%20y='50.27'%20width='25.14'%20height='25.14'/%3e%3crect%20x='100.54'%20y='50.27'%20width='25.14'%20height='25.14'/%3e%3crect%20x='50.27'%20y='100.54'%20width='25.14'%20height='25.14'/%3e%3crect%20x='100.54'%20y='100.54'%20width='25.14'%20height='25.14'/%3e%3c/g%3e%3c/svg%3e"
              />
            </a>
          </el-icon>
          <span v-if="!isCollapse" class="font-bold">PAYAMPARDAZ - NARIN</span>
        </el-menu-item>
      </div>
      <div><el-divider></el-divider></div>

      <el-menu-item
        class="flex flex-row justify-center items-c"
        route="/ddw"
        index="2"
      >
        <div class="h-full">
          <Icon name="ph:squares-four-fill"></Icon>
        </div>
        <div v-show="!isCollapse">Dashboard</div>
      </el-menu-item>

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
  background-color: black;
}
.is-active {
  background-color: rgba(133, 172, 255, 0.82);
}
</style>
