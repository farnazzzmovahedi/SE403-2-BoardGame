import { ElNotification } from 'element-plus'

interface NotificationData {
  type: string
  table_id?: number
  table_number?: number
  reservation_id: number
  customer_name: string
  start_time: string
}

interface NotificationConfig {
  formatMessage: (data: NotificationData) => string
}

type NotificationType = 'reservation_alert'

// Function to convert Arabic numerals to Persian numerals
const toPersianNumber = (num: number): string => {
  const persianDigits = ['۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹']
  return num.toString().replace(/[0-9]/g, (w) => persianDigits[+w])
}

const notificationMessages: Record<NotificationType, NotificationConfig> = {
  reservation_alert: {
    formatMessage: (data: NotificationData) => `رزرو میز ${toPersianNumber(data.table_number || data.table_id || 0)} تا <strong>۳۰ دقیقه</strong> دیگر شروع می‌شود`
  }
}

export default defineNuxtPlugin(() => {
  const connectWebSocket = () => {
    console.log('Attempting to connect to WebSocket...')
    const ws = new WebSocket('ws://localhost:8001/ws/notifications/')
    
    ws.onopen = () => {
      console.log('WebSocket connection established')
    }
    
    ws.onmessage = (event) => {
      console.log('Received WebSocket message:', event.data)
      try {
        const data = JSON.parse(event.data) as NotificationData
        console.log('Parsed message data:', data)
        
        if (data.type === 'reservation_alert') {
          const notificationConfig = notificationMessages[data.type as NotificationType]
          if (notificationConfig) {
            const formattedMessage = notificationConfig.formatMessage(data)
            
            // Show Element Plus notification
            const notification = ElNotification({
              message: formattedMessage,
              type: 'warning',
              duration: 0, // 0 means it won't auto close
              position: 'top-right',
              showClose: true,
              dangerouslyUseHTMLString: true,
              customClass: 'rtl-notification',
              offset: 20,
              onClick: () => {
                notification.close()
              }
            })
          }
        }
      } catch (error) {
        console.error('Error parsing WebSocket message:', error)
      }
    }
    
    ws.onclose = (event) => {
      console.log('WebSocket connection closed:', event.code, event.reason)
      // Try to reconnect after 5 seconds
      setTimeout(connectWebSocket, 5000)
    }
    
    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
      // Try to reconnect after 5 seconds
      setTimeout(connectWebSocket, 5000)
    }
  }
  
  // Connect when the app starts
  connectWebSocket()
}) 