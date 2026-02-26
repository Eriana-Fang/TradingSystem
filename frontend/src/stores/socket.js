import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { io } from 'socket.io-client'
import { useAuthStore } from './auth'
import { ElNotification } from 'element-plus'

export const useSocketStore = defineStore('socket', () => {
  const socket = ref(null)
  const isConnected = ref(false)
  const priceUpdates = ref({})
  const lastUpdate = ref(null)
  
  const authStore = useAuthStore()
  
  const connect = () => {
    if (socket.value?.connected) return
    
    socket.value = io('http://localhost:5000/market', {
      transports: ['websocket'],
      autoConnect: true
    })
    
    socket.value.on('connect', () => {
      console.log('✅ WebSocket 已连接')
      isConnected.value = true
      
      // 认证
      if (authStore.token) {
        socket.value.emit('authenticate', { token: authStore.token }, (response) => {
          if (response.success) {
            console.log('WebSocket 认证成功')
          }
        })
      }
    })
    
    socket.value.on('disconnect', () => {
      console.log('❌ WebSocket 已断开')
      isConnected.value = false
    })
    
    // 监听价格更新
    socket.value.on('price_update', (data) => {
      data.stocks.forEach(stock => {
        priceUpdates.value[stock.id] = {
          ...stock,
          timestamp: Date.now()
        }
      })
      lastUpdate.value = Date.now()
    })
    
    // 监听订单成交通知
    socket.value.on('order_filled', (data) => {
      ElNotification({
        title: '订单成交',
        message: `${data.type === 'BUY' ? '买入' : '卖出'} ${data.stock} ${data.quantity}股 @ ¥${data.price}`,
        type: 'success',
        duration: 5000
      })
    })
  }
  
  const disconnect = () => {
    socket.value?.disconnect()
  }
  
  const subscribeStocks = (symbols) => {
    socket.value?.emit('subscribe_stocks', { symbols })
  }
  
  return {
    socket,
    isConnected,
    priceUpdates,
    lastUpdate,
    connect,
    disconnect,
    subscribeStocks
  }
})