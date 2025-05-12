<template>
  <Icon :icon="starIcon" width="24" height="24" class="text-yellow-400" />
</template>

<script setup>
import { computed } from 'vue'
import { Icon } from '@iconify/vue'

const props = defineProps({
  rating: {
    type: Number,
    required: true,
    validator: (value) => value >= 0 && value <= 5,
  }
})

const starIcon = computed(() => {
  const r = props.rating

  if (r >= 4.75) return 'fluent:star-12-filled'
  if (r >= 3.25) return 'fluent:star-three-quarter-12-regular'
  if (r >= 1.75) return 'fluent:star-one-quarter-12-regular'
  return 'fluent:star-12-regular'
})
</script>
