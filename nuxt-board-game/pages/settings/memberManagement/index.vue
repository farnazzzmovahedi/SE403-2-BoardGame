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
        @deleted="handleMemberDeleted"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRuntimeConfig } from "#imports";
import { useAuth } from "~/composables/useAuth";
import MembersList from '~/components/MembersList.vue';
import AddUserForm from '~/components/AddUserForm.vue';
import EmployeeForm from '~/components/EmployeeForm.vue';

const config = useRuntimeConfig();
const apiBase = config.public.apiBase;
const { accessToken, user, authInit } = useAuth();

// List of current members
const members = ref([]);
const showEditModal = ref(false);
const selectedMember = ref(null);
const isLoading = ref(true);
const fetchErrorMessage = ref("");

onMounted(async () => {
  try {
    // Initialize auth
    authInit();

    // Get token from accessToken or localStorage
    const token = accessToken.value || localStorage.getItem("accessToken");
    if (!token) {
      console.error("توکن یافت نشد");
      return;
    }

    const { data: membersData, error: fetchError } = await useFetch(
      `${apiBase}employees/`,
      {
        method: "GET",
        headers: { 
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
      }
    );

    if (fetchError.value) {
      fetchErrorMessage.value = "خطا در بارگذاری لیست کارمندان: " + (fetchError.value.message || "");
      members.value = [];
    } else if (membersData.value) {
      // Map user_id to id for MembersList compatibility
      members.value = membersData.value.map((m) => ({
        id: m.user_id,
        first_name: m.first_name,
        last_name: m.last_name,
        email: m.email,
      }));
    }
  } catch (err) {
    console.error("خطای ناگهانی:", err);
    fetchErrorMessage.value = "خطای ناگهانی در بارگذاری لیست کارمندان";
  } finally {
    isLoading.value = false;
  }
});

const handleMemberAdded = (newMember) => {
  members.value.push(newMember);
};

const handleEditMember = (member) => {
  selectedMember.value = member;
  showEditModal.value = true;
};

const handleMemberDeleted = (deletedId) => {
  members.value = members.value.filter(m => m.id !== deletedId);
  showEditModal.value = false;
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

