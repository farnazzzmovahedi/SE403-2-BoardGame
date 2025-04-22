<template>
  <div
    class="flex h-screen w-screen justify-start gap-10 pl-10 pt-10 box-border bg-ghostWhite"
  >
    <div>
      <SideBar></SideBar>
    </div>
    <div class="flex flex-col w-full gap-10">
      <NavBar></NavBar>
      <div class="rounded-tl-[2.5rem] p-5 bg-white h-screen">
        <slot></slot>
      </div>
      <ItemCard
      image="@\assets\images\wingspan.png"
      title="Mehrazin marzough"
      players="2-6"
      duration="2"
    />
    </div>
  </div>
</template>

<script setup lang="ts">
import NavBar from '~/components/NavBar.vue';

const { fetchUser } = useAuth();

onMounted(() => {
    fetchUser();
});
</script>
