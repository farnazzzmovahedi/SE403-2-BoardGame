<template>
  <div class="flex flex-row gap-8 h-[40rem]">
    <!-- Game Image Container -->
<!-- Game Image Container -->
<div class="relative w-64 h-full flex items-center justify-center overflow-hidden">
  <!-- Blue Rounded Background -->
  <div class="absolute inset-0 bg-[#C6E6E5] rounded-[80px] z-0"></div>

  <!-- Fixed-size Image -->
  <div class="relative z-10">
    <img
      src="@/assets/images/wingspan.png"
      alt="Boardgame box"
      class="h-[90%] w-auto max-w-100 object-contain"
    />
  </div>
</div>

      <!-- Description Container -->
    <div class="flex-1 bg-white rounded-[80px] shadow-lg space-y-4 overflow-y-auto">
      <!-- Title and rating -->
      <div class="flex items-center justify-between text-2xl text-gray-500 font-semibold p-10">
        <h1>ارباب حلقه‌ها</h1>
        <div class="flex items-center justify-between text-gray-400">
      <!-- Template -->
<span class="ml-1">{{ rating.toLocaleString('fa-IR') }}</span>
  <RatingStar :rating="rating" />
    </div>
      </div>
       <hr class="border border-gray" />
      <!-- Description -->
      <p class="text-gray-500  leading-relaxed  p-10">
        لورم ایپسوم متن ساختگی با تولید سادگی نامفهوم از صنعت چاپ،
        و با استفاده از طراحان گرافیک است، چاپگرها و متون بلکه روزنامه و مجله در ستون و سطرآنچنان که لازم است.
      </p>

      <!-- Game Info -->
<div class="grid sm:grid-cols-3 gap-2 text-gray-500 p-10">
  <div class="flex items-center">
    <Icon name="material-symbols:group" class="text-gray-600 w-5 h-5" />
    <span>۲-۶ نفر</span>
  </div>
  <div class="flex items-center">
    <Icon name="material-symbols:alarm" class="text-gray-600 w-5 h-5" />
    <span>۴ ساعت</span>
  </div>
  <div class="flex items-center">
    <Icon name="ion:sad-sharp" class="text-gray-600 w-5 h-5" />
    <span>دشوار</span>
  </div>
  <div class="flex items-center">
    <Icon name="iconoir:design-nib-solid" class="text-gray-600 w-5 h-5" />
    <span>علی بکایی</span>
  </div>
  <div class="flex items-center">
    <Icon name="material-symbols:swords-rounded" class="text-gray-600 w-5 h-5" />
    <span>حماسی</span>
</div>
</div>

<hr class="border border-gray" />
      <!-- Buttons -->
      <div class="flex gap-4 mt-4">
      <div class="flex items-center">
        <Icon name="material-symbols:inventory-2" class="text-gray-600 w-5 h-5" /><span>تعداد نسخه موجود: 12</span></div>      
        <button class="bg-teal-600 hover:bg-teal-700 text-white px-6 py-2 rounded-xl">ویرایش</button>
        <button class="border border-red-500 text-red-500 px-6 py-2 rounded-xl hover:bg-red-50">حذف</button>
      </div>
    </div>
  </div>

</template>

<script setup>
const rating = 4.2
</script>

