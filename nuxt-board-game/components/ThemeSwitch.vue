<template>
  <div class="flex items-center justify-center">
    <el-switch
      v-model="isDark"
      :active-icon="Moon"
      :inactive-icon="Sunny"
      active-text="Dark Mode"
      inactive-text="Light Mode"
      inline-prompt
      class="custom-switch"
    
    />
  </div>
</template>

<script setup>
import { useDark, useToggle } from "@vueuse/core";
import { Moon, Sunny } from "@element-plus/icons-vue";

// Using VueUse to detect and toggle dark mode
const isDark = useDark(); // Reactive variable for dark mode state
const toggleDark = useToggle(isDark); // Toggle function for switching modes
</script>

<style scoped>
.custom-switch {
  /* Override the background colors using the CSS variables */
  --el-switch-on-color: #374151; /* Dark mode background (on) */
  --el-switch-off-color: #ffc400f8; /* Light mode background (off) */
}

/* Additional styling for the icons */
.custom-switch .el-switch__icon {
  font-size: 24px;
  fill: #FFF; /* Set the default color for the icons */
}

/* Specific icon colors */
.custom-switch .el-switch__icon .moon-icon {
  fill: #374151; /* Dark mode icon color */
}
.custom-switch .el-switch__icon .sunny-icon {
  fill: #FBBF24; /* Light mode icon color */
}
</style>
