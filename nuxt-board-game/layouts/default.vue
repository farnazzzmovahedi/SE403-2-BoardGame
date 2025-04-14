<template>
  <div
    class="flex h-screen w-screen justify-start gap-10 pl-10 pt-10 box-border bg-ghostWhite"
  >
    <div>
      <SideBar></SideBar>
    </div>
    <div class="flex flex-col w-full gap-10 mt-10">
      <header class="mr-10">نوار بالایی</header>
      <div class="rounded-tl-[2.5rem] p-5 bg-white h-screen">
        <slot></slot>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const { accessToken, user, fetchUser } = useAuth();

onMounted(() => {
    fetchUser();
});
</script>
