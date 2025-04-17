<template>
    <div class="navbar flex items-center justify-between px-10 rounded-3xl w-full" style="height: 50px;">
      <!-- Title -->
      <div class="text-[#282828C2] font-bold text-2xl">داشبورد اصلی</div>
  
      <!-- Notification Icon -->
      <div class="relative cursor-pointer">
        <div class="w-12 h-12 rounded-full bg-white flex items-center justify-center relative">
          <Icon
            name="material-symbols:notifications-rounded"
            size="40"
            class="text-[#2bafa0]"
          />
          <span
            class="absolute top-0 left-0 bg-yellow-500 text-black text-[13px] w-5 h-5 flex items-center justify-center rounded-full"
          >
            12
          </span>
        </div>
      </div>
    </div>
  </template>