<template>
  <transition name="fade">
    <div
      v-if="isDeleteTableModalOpen"
      class="fixed inset-0 z-50 flex items-center justify-center bg-black/50"
    >
      <div
        class="bg-white rounded-2xl shadow-lg w-full max-w-96 p-6 relative px-4"
      >
        <!-- دکمه ضربدر -->
        <button
          class="absolute top-2 right-2 text-gray-500 hover:text-red-500"
          @click="closeDeleteTableModal"
        >
          ✕
        </button>

        <!-- عنوان -->
        <h2 class="text-xl font-semibold mb-6 text-center">حذف میز</h2>

        <!-- انتخاب میز -->
        <el-select
          v-model="selectedTableId"
          placeholder="انتخاب شماره میز"
          class="w-full"
          filterable
        >
          <el-option
            v-for="table in tableList"
            :key="table.table_id"
            :label="`میز ${toPersianDigits(table.table_number)} - ظرفیت ${toPersianDigits(table.capacity)}`"
            :value="table.table_id"
          />
        </el-select>

        <p v-if="errorMessage" class="text-red-500 text-sm mt-2 text-center">
          {{ errorMessage }}
        </p>

        <!-- دکمه‌ها -->
        <div class="flex flex-col gap-2 mt-6">
          <el-button
            type="danger"
            class="w-full"
            :disabled="!selectedTableId"
            @click="handleDelete"
          >
            حذف
          </el-button>
          <el-button
            class="w-full !border-1 !border-primary !text-primary"
            @click="closeDeleteTableModal"
          >
            بازگشت
          </el-button>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { ref } from "vue";
import { useTable } from "@/composables/useTable";
import { toPersianDigits } from '~/composables/usePersianText';

const {
  tableList,
  deleteTable,
  closeDeleteTableModal,
  isDeleteTableModalOpen,
} = useTable();

const selectedTableId = ref(null);
const errorMessage = ref("");

const handleDelete = async () => {
  if (!selectedTableId.value) {
    errorMessage.value = "لطفاً یک میز را انتخاب کنید";
    return;
  }

  await deleteTable(selectedTableId.value);
  selectedTableId.value = null;
  errorMessage.value = "";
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
</style>
