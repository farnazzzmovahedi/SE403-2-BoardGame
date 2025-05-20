<template>
  <div class="member-management-page p-6">
    <div class="flex flex-col md:flex-row gap-10 w-full h-full">
      <MembersList :members="members" @edit-member="handleEditMember" />
      <AddUserForm @member-added="handleMemberAdded" />
    </div>

    <!-- Edit Modal -->
    <el-dialog
      v-model="showEditModal"
      :show-close="false"
      width="500px"
      class="edit-modal"
      :modal-class="'bg-black/50'"
    >
      <EmployeeForm
        v-if="selectedMember"
        :member-data="selectedMember"
        @close="showEditModal = false"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRuntimeConfig } from "#imports";
import MembersList from '~/components/MembersList.vue';
import AddUserForm from '~/components/AddUserForm.vue';
import EmployeeForm from '~/components/EmployeeForm.vue';

const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

// List of current members
const members = ref([]);
const showEditModal = ref(false);
const selectedMember = ref(null);

// Fetch members from API (فعلاً غیرفعال چون API آماده نیست)
const { data: membersData, error: fetchError, pending: fetchPending } = await useFetch(
  `${apiBase}employees/`,
  {
    method: "GET",
    headers: { "Content-Type": "application/json" },
  }
);

onMounted(() => {
  // اگر API آماده بود، این بخش رو فعال کنید
  // if (fetchError.value) {
  //   ElMessage.error("خطا در بارگذاری لیست کارمندان: " + fetchError.value.message);
  //   console.error("Fetch error:", fetchError.value);
  // } else {
  //   members.value = membersData.value || [];
  // }
  // داده‌های تستی موقت
  members.value = [
    { id: 1, first_name: "علی", last_name: "رحیمی", email: "ali@example.com" },
    { id: 2, first_name: "سارا", last_name: "کریمی", email: "sara@example.com" },
  ];
});

const handleMemberAdded = (newMember) => {
  members.value.push(newMember);
};

const handleEditMember = (member) => {
  selectedMember.value = member;
  showEditModal.value = true;
};
</script>

<style scoped>
.edit-modal :deep(.el-dialog) {
  border-radius: 30px !important;
  overflow: hidden !important;
  background: transparent !important;
  box-shadow: none !important;
  box-shadow: 0 0 0 0 transparent !important;
}

.edit-modal :deep(.el-dialog__header) {
  display: none;
}

.edit-modal :deep(.el-dialog__body) {
  padding: 0;
}

.edit-modal :deep(.el-overlay) {
  background: rgba(0, 0, 0, 0.5) !important;
}
</style>

