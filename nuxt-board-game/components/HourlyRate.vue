<template>
  <div
    class="flex justify-between items-center bg-white shadow-sm rounded-2xl p-2 w-80"
    dir="rtl"
  >
    <!-- Title and Rate -->
    <div class="flex flex-col gap-1">
      <span class="text-sm text-gray-600">تعرفه ساعتی</span>
      <div v-if="!isEditing" class="text-xl font-bold text-gray-500">
        {{ hourlyRate }} تومان
      </div>
      <el-input
        v-else
        v-model="editedRate"
        size="small"
        class="w-32"
        @keyup.enter="saveRate"
      />
    </div>

    <!-- Centered Button -->
    <div class="flex flex-col h-full w-[100px]">
        <el-button
        type="primary"
        @click="toggleEdit"
        >
        {{ isEditing ? 'ذخیره' : 'ویرایش' }}
        </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';

const hourlyRate = ref(75000);
const editedRate = ref(hourlyRate.value);
const isEditing = ref(false);

const toggleEdit = () => {
  if (isEditing.value) {
    saveRate();
  } else {
    editedRate.value = hourlyRate.value;
    isEditing.value = true;
  }
};

const saveRate = () => {
  hourlyRate.value = editedRate.value;
  isEditing.value = false;
};
</script>
