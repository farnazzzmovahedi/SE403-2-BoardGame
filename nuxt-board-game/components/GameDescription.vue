<template>
  <div dir="rtl" class="flex flex-col md:flex-row gap-8 h-[32rem]">
    <!-- Game Image Container -->
<!-- Game Image Container -->
<div class="relative w-48 h-full flex items-center justify-center overflow-visible">
  <!-- Blue Rounded Background -->
  <div class="absolute inset-0 bg-[#C6E6E5] rounded-[40px] z-0"></div>

  <!-- Fixed-size Image -->
  <div class="relative z-10">
    <img
      src="@/assets/images/wingspan.png"
      alt="Boardgame box"
      class="h-[90%] w-[300px] object-contain"
    />
  </div>
</div>



    <!-- Description Container -->
    <div class="flex-1 bg-white rounded-[32px] shadow-lg space-y-4 overflow-y-auto">
      <!-- Title and rating -->
      <div class="flex items-center justify-between  p-10">
        <h1 class="text-2xl">ارباب حلقه‌ها</h1>
        <div class="flex items-center text-yellow-500 text-lg font-semibold">
          <span>⭐</span>
          <span class="mr-1">۴.۲</span>
        </div>
      </div>
       <hr class="border border-gray" />
      <!-- Description -->
      <p class="text-gray-600  leading-relaxed  p-10">
        لورم ایپسوم متن ساختگی با تولید سادگی نامفهوم از صنعت چاپ، و با استفاده از طراحان گرافیک است.
        چاپگرها و متون بلکه روزنامه و مجله در ستون و سطرآنچنان که لازم است.
      </p>

      <!-- Game Info -->
      <div class="grid grid-cols-2 sm:grid-cols-3 gap-4 text-gray-700   p-10">
        <div class="flex items-center gap-2"><i class="fas fa-users"></i><span>۲-۶ نفر</span></div>
        <div class="flex items-center gap-2"><i class="fas fa-clock"></i><span>۴ ساعت</span></div>
        <div class="flex items-center gap-2"><i class="fas fa-sad-tear"></i><span>دشوار</span></div>
        <div class="flex items-center gap-2"><i class="fas fa-feather-alt"></i><span>حماسی</span></div>
        <div class="flex items-center gap-2"><i class="fas fa-pen"></i><span>علی بکایی</span></div>
      </div>
<hr class="border border-gray" />
      <!-- Buttons -->
      <div class="flex gap-4 mt-4">
        <button class="bg-teal-600 hover:bg-teal-700 text-white px-6 py-2 rounded-xl">ویرایش</button>
        <button class="border border-red-500 text-red-500 px-6 py-2 rounded-xl hover:bg-red-50">حذف</button>
      </div>
    </div>
  </div>
</template>
