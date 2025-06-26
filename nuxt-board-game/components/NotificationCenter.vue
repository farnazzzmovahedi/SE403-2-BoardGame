<template>
  <div class="fixed top-4 right-4 z-50 space-y-2">
    <el-alert
      v-for="notification in notifications"
      :key="notification.id"
      :title="notification.message"
      :type="notification.type"
      :closable="true"
      @close="removeNotification(notification.id)"
      class="w-96"
      :show-icon="true"
      effect="dark"
    />
  </div>
</template>

<script setup lang="ts">
import { useNotificationStore } from '~/stores/notification'
import { storeToRefs } from 'pinia'

const notificationStore = useNotificationStore()
const { notifications } = storeToRefs(notificationStore)
const { removeNotification } = notificationStore
</script>

<style scoped>
.el-alert {
  direction: rtl;
  text-align: right;
}
</style> 