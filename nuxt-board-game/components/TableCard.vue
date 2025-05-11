<template>
  <div
    class="relative rounded-xl border-2 shadow-md transition-all text-white font-bold"
    :class="tableColor"
    :style="{
      width: `${width}px`,
      height: '150px',
    }"
  >
    <span class="absolute text-gray-400 inset-0 flex items-center justify-center text-lg"
    :class="textColor">
      میز شماره {{ table.table_number }}
    </span>

    <!-- صندلی‌ها -->
    <template v-for="(seat, index) in seatPositions" :key="index">
      <div
        class="absolute w-10 h-8  bg-gray-300 rounded-sm"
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
