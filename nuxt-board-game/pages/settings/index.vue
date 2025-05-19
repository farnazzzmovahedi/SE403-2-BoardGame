<!-- pages/settings.vue -->
<template>
  <div class="flex flex-col md:flex-row p-6 gap-10 w-full h-full">
    <MembersList :members="members" />
    <AddUserForm @member-added="handleMemberAdded" />
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRuntimeConfig } from "#imports";
import MembersList from '~/components/MembersList.vue';
import AddUserForm from '~/components/AddUserForm.vue';

const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

// List of current members
const members = ref([]);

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
</script>

<style scoped>
/* No additional styles needed as they are handled by the child components */
</style>