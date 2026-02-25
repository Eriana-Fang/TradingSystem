<template>
  <div id="app">
    <el-container v-if="authStore.isAuthenticated">
      <el-aside width="200px" class="sidebar">
        <div class="logo">
          <el-icon size="32"><TrendCharts /></el-icon>
          <span>Trading Pro</span>
        </div>
        <el-menu
          :default-active="$route.path"
          router
          background-color="#1a1a2e"
          text-color="#fff"
          active-text-color="#00d4ff"
        >
          <el-menu-item index="/">
            <el-icon><HomeFilled /></el-icon>
            <span>概览</span>
          </el-menu-item>
          <el-menu-item index="/market">
            <el-icon><TrendCharts /></el-icon>
            <span>市场行情</span>
          </el-menu-item>
          <el-menu-item index="/portfolio">
            <el-icon><Wallet /></el-icon>
            <span>我的持仓</span>
          </el-menu-item>
          <el-menu-item index="/history">
            <el-icon><List /></el-icon>
            <span>交易记录</span>
          </el-menu-item>
        </el-menu>
        
        <div class="user-section">
          <el-divider />
          <div class="user-info">
            <el-avatar :size="40" :icon="UserFilled" />
            <div class="user-details">
              <div class="username">{{ authStore.user?.username }}</div>
              <div class="balance">¥{{ formatMoney(authStore.user?.balance) }}</div>
            </div>
          </div>
          <el-button type="danger" plain size="small" @click="handleLogout" style="width: 100%; margin-top: 10px;">
            退出登录
          </el-button>
        </div>
      </el-aside>
      
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
    
    <router-view v-else />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'
import { ElMessageBox } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()

onMounted(() => {
  if (authStore.token) {
    authStore.fetchUser()
  }
})

const formatMoney = (value) => {
  if (!value) return '0.00'
  return value.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const handleLogout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    authStore.logout()
    router.push('/login')
  })
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  background: #0f0f1e;
  color: #fff;
}

#app {
  height: 100vh;
}

.sidebar {
  background: #1a1a2e;
  border-right: 1px solid #2a2a3e;
  display: flex;
  flex-direction: column;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  font-size: 20px;
  font-weight: bold;
  color: #00d4ff;
  border-bottom: 1px solid #2a2a3e;
}

.el-menu {
  border-right: none !important;
  flex: 1;
}

.user-section {
  padding: 20px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-details {
  flex: 1;
}

.username {
  font-weight: 500;
  color: #fff;
}

.balance {
  font-size: 12px;
  color: #00d4ff;
  font-family: 'Courier New', monospace;
}

.main-content {
  background: #0f0f1e;
  padding: 20px;
  overflow-y: auto;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #1a1a2e;
}

::-webkit-scrollbar-thumb {
  background: #2a2a3e;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #3a3a4e;
}
</style>