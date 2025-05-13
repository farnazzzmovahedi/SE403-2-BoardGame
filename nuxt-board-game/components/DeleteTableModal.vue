<template>
  <transition name="fade">
    <div
      v-if="isModalOpen"
      class="fixed inset-0 z-50 flex items-center justify-center bg-black/50"
    >
      <div
        class="bg-white rounded-2xl shadow-lg w-full max-w-96 p-6 relative px-9"
      >
        <!-- دکمه ضربدر -->
        <button
          class="absolute top-2 right-2 text-gray-500 hover:text-red-500"
          @click="closeTableModal"
        >
          ✕
        </button>

        <!-- عنوان -->
        <h2 class="text-xl font-semibold mb-4">حذف میز</h2>

        <!-- ورودی شماره میز -->
        <el-input
          type="number"
          v-model="tableNumber"
          placeholder="شماره میز"
          class="mb-1"
        >
        <template #prefix>
        <Icon size="20" name="ic:round-numbers"></Icon>
        </template>
        </el-input>
        <p v-if="error" class="text-red-500 text-sm mt-1">{{ error }}</p>

        <!-- دکمه‌ها -->
        <div
          class="flex !w-full items-center flex-col justify-center gap-2 mt-6"
        >
          <el-button
            type="danger"
            class="w-full flex justify-center items-center"
            @click="deleteTable"
            >حذف</el-button
          >
          <el-button
            class="w-full flex justify-center items-center !border-1 !border-primary !text-primary"
            @click="closeTableModal"
            >بازگشت</el-button
          >
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { useTable } from "@/composables/useTable";

const {
  isModalOpen,
  tableNumber,
  capacity,
  errorMessage,
  closeTableModal,
  deteleTable,
} = useTable();

const deteleTable = () => {
  deteleTable();
};
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: all 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
.el-button + .el-button {
  margin-left: 0px;
}

.el-button--primary:hover {
  background-color: rgba(0, 168, 150, 0.6) !important;
}
</style>
