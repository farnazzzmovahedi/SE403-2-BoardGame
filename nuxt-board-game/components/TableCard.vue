<template>
  <div
    class="relative rounded-xl border-2 shadow-md transition-all text-white font-bold group"
    :class="tableColor"
    :style="{
      width: `${width}px`,
      height: '150px',
    }"
  >
    <span 
      class="absolute text-gray-400 inset-0 flex items-center justify-center text-lg transition-all duration-300 group-hover:left-[80%] group-hover:rotate-90 group-hover:text-sm"
      :class="textColor">
      میز شماره {{ table.table_number }}
    </span>

    <!-- Table Information -->
    <div class="absolute inset-0 flex flex-col items-center justify-center opacity-0 group-hover:opacity-100 transition-all duration-300">
      <div class="transform translate-y-4 group-hover:translate-y-0 transition-all duration-300">
        <p class="text-sm mb-2">مدت زمان نشست: 2:25:21</p>
        <p class="text-sm mb-2">بازی ها: Wingspan, avalon</p>
        <p class="text-sm">ظرفیت میز: {{ table.capacity }} نفره</p>
      </div>
    </div>

    <!-- صندلی‌ها -->
    <template v-for="(seat, index) in seatPositions" :key="index">
      <div
        class="absolute w-10 h-8 bg-gray-300 rounded-sm"
        :style="seat"
      />
    </template>
  </div>
</template>

<script setup>
const props = defineProps({
  table: {
    type: Object,
    required: true,
  },
})

const width = computed(() => 200 + props.table.capacity * 20)
const textColor = computed(() => {
  switch (props.table.status) {
    case 'در دسترس':
      return 'text-gray-500';
    case 'رزرو شده':
      return 'text-gray-500';
    case 'در حال استفاده':
      return 'text-white';
    default:
      return 'bg-gray-400';
  }
})
const tableColor = computed(() => {
  switch (props.table.status) {
    case 'در دسترس':
      return 'border-primary';
    case 'رزرو شده':
      return 'border-yellow-500';
    case 'در حال استفاده':
      return 'bg-primary';
    default:
      return 'bg-gray-400';
  }
})

// قرارگیری صندلی‌ها در لبه‌ها (بالا و پایین به طور متناوب)
const seatPositions = computed(() => {
  const positions = []
  const seatSpacing = width.value / (Math.ceil(props.table.capacity / 2) + 1)

  for (let i = 0; i < props.table.capacity; i++) {
    const isTop = i % 2 === 0 // یک در میان بالا و پایین
    const left = seatSpacing * (Math.floor(i / 2) + 1) - 20
    const top = isTop ? -40 : 157 // فاصله بیشتر برای بالا

    positions.push({
      left: `${left}px`,
      top: `${top}px`,
    })
  }

  return positions
})
</script>
