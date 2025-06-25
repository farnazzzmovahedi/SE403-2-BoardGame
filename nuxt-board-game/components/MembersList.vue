<template>
  <div class="bg-white p-12 shadow space-y-4 w-[60%] rounded-[40px]">
    <h2 class="text-lg font-semibold mb-4">اعضای کافه</h2>

    <div
      v-if="members && members.length > 0"
      class="overflow-y-auto overflow-x-hidden max-h-[600px]"
    >
      <div
        v-for="(member, index) in members"
        :key="member.id"
        class="flex items-center justify-between p-2 m-3 mx-5 px-5 rounded-[50px]
               transition-all duration-600 ease-in-out
               hover:shadow-[2px_4px_18.3px_1px_rgba(0,0,0,0.11)] hover:scale-[1.02]"
      >
        <div class="flex items-center space-x-3 space-x-reverse overflow-hidden">
          <el-avatar
            :size="40"
            src="/images/default-avatar.png"
            class="!bg-primary"
          />
          <div class="text-right overflow-hidden">
            <p class="text-sm font-medium truncate text-left ml-3">
              {{ member.first_name }} {{ member.last_name }}
            </p>
            <p class="text-xs text-gray-500 truncate text-left ml-3">
              {{ member.email }}
            </p>
          </div>
        </div>
        <el-icon
          class="cursor-pointer text-gray-400 hover:text-gray-600"
          @click="handleEdit(member)"
        >
          <Edit />
        </el-icon>
      </div>
    </div>

    <p v-else class="text-center text-gray-500">هیچ عضوی یافت نشد</p>
  </div>
</template>

<script setup lang="ts">
import { Edit } from "@element-plus/icons-vue";

const emit = defineEmits(["edit-member"]);

defineProps<{
  members: Array<{
    id: number;
    first_name: string;
    last_name: string;
    email: string;
  }>;
}>();

const handleEdit = (member) => {
  emit("edit-member", member);
};
</script>

<style scoped>
/* Scrollbar styling */
.overflow-y-auto {
  scrollbar-width: thin;
  scrollbar-color: #d1d5db #f3f4f6;
}
.overflow-y-auto::-webkit-scrollbar {
  width: 8px;
}
.overflow-y-auto::-webkit-scrollbar-track {
  background: #f3f4f6;
}
.overflow-y-auto::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 4px;
}
</style>
