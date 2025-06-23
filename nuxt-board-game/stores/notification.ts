import { defineStore } from 'pinia'

interface Notification {
  id: number
  message: string
  type: 'success' | 'warning' | 'info' | 'error'
  timestamp: number
}

export const useNotificationStore = defineStore('notification', {
  state: () => ({
    notifications: [] as Notification[],
    nextId: 1
  }),
  
  actions: {
    addNotification(message: string, type: 'success' | 'warning' | 'info' | 'error' = 'info') {
      const notification: Notification = {
        id: this.nextId++,
        message,
        type,
        timestamp: Date.now()
      }
      this.notifications.push(notification)
    },
    
    removeNotification(id: number) {
      const index = this.notifications.findIndex(n => n.id === id)
      if (index !== -1) {
        this.notifications.splice(index, 1)
      }
    }
  }
}) 