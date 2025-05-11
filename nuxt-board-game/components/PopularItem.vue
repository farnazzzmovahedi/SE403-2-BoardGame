<template>
<div class="flex items-center gap-4 pl-4">
<button
        class="text-gray-500 rounded-full flex pl-1"
        @click="closeAddGameModal"
      >
      <div class="flex w-[60px] h-[60px] rounded-[17px] bg-[#6DB7B275] items-center justify-center">
        <img src="@\assets\images\wingspan.png" class="w-[40px] h-[50px] rounded-xl"/>
        </div>
    <div class="flex flex-col text-left pl-4 gap-1 items-center">
      <span class="font-bold text-lg">ارباب حلقه‌ها</span>
      <span class="text-sm text-gray-400">۱۰۲ بار بازی شده</span>
    </div>
      </button>
  </div>
</template>
    