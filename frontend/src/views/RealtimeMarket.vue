<template>
  <div class="realtime-market">
    <h1 class="page-title">
      实时行情
      <el-tag :type="socketStore.isConnected ? 'success' : 'danger'" size="small">
        {{ socketStore.isConnected ? '实时连接中' : '已断开' }}
      </el-tag>
    </h1>
    
    <el-row :gutter="20">
      <el-col :span="16">
        <div class="market-table">
          <el-table 
            :data="stocksWithRealtime" 
            style="width: 100%"
            highlight-current-row
            @row-click="selectStock"
          >
            <el-table-column prop="symbol" label="代码" width="100">
              <template #default="{ row }">
                <span class="stock-symbol">{{ row.symbol }}</span>
                <div class="stock-name">{{ row.name }}</div>
              </template>
            </el-table-column>
            
            <el-table-column label="最新价" width="120" align="right">
              <template #default="{ row }">
                <span class="price" :class="getPriceClass(row)">
                  {{ getRealtimePrice(row) }}
                </span>
              </template>
            </el-table-column>
            
            <el-table-column label="涨跌" width="100" align="right">
              <template #default="{ row }">
                <span :class="getPriceClass(row)">
                  {{ getRealtimeChange(row) >= 0 ? '+' : '' }}{{ getRealtimeChange(row) }}
                </span>
              </template>
            </el-table-column>
            
            <el-table-column label="涨跌幅" width="100" align="right">
              <template #default="{ row }">
                <span :class="getPriceClass(row)">
                  {{ getRealtimeChangePercent(row) }}%
                </span>
              </template>
            </el-table-column>
            
            <el-table-column label="走势" width="150">
              <template #default="{ row }">
                <div class="mini-chart">
                  <sparkline :data="row.priceHistory || []" :color="getSparklineColor(row)" />
                </div>
              </template>
            </el-table-column>
            
            <el-table-column label="操作" width="120" align="center">
              <template #default="{ row }">
                <el-button type="primary" size="small" @click.stop="selectStock(row)">
                  交易
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
      
      <el-col :span="8">
        <AdvancedTradePanel 
          v-if="selectedStock"
          :stock="selectedStock"
          :position="getPosition(selectedStock.id)"
          @trade-success="handleTradeSuccess"
        />
        
        <div v-else class="select-hint">
          <el-empty description="点击左侧股票开始交易" />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useTradingStore } from '../stores/trading'
import { useSocketStore } from '../stores/socket'
import AdvancedTradePanel from '../components/AdvancedTradePanel.vue'

const tradingStore = useTradingStore()
const socketStore = useSocketStore()

const selectedStock = ref(null)
const priceHistory = ref({})  // 存储价格历史用于迷你图表

// 合并实时价格数据
const stocksWithRealtime = computed(() => {
  return tradingStore.stocks.map(stock => {
    const realtime = socketStore.priceUpdates[stock.id]
    const history = priceHistory.value[stock.id] || []
    
    // 记录价格历史
    if (realtime && (!history.length || history[history.length-1] !== realtime.price)) {
      if (!priceHistory.value[stock.id]) priceHistory.value[stock.id] = []
      priceHistory.value[stock.id].push(realtime.price)
      if (priceHistory.value[stock.id].length > 20) {
        priceHistory.value[stock.id].shift()
      }
    }
    
    return {
      ...stock,
      realtimePrice: realtime?.price,
      realtimeChange: realtime?.change,
      realtimeChangePercent: realtime?.change_percent,
      priceHistory: priceHistory.value[stock.id] || []
    }
  })
})

const getRealtimePrice = (stock) => {
  return stock.realtimePrice || stock.current_price
}

const getRealtimeChange = (stock) => {
  return stock.realtimeChange !== undefined ? stock.realtimeChange : stock.price_change
}

const getRealtimeChangePercent = (stock) => {
  const pct = stock.realtimeChangePercent !== undefined ? stock.realtimeChangePercent : stock.price_change_percent
  return (pct >= 0 ? '+' : '') + pct
}

const getPriceClass = (stock) => {
  const change = getRealtimeChange(stock)
  return change >= 0 ? 'up' : 'down'
}

const getSparklineColor = (stock) => {
  return getPriceClass(stock) === 'up' ? '#00d4ff' : '#ff4757'
}

const getPosition = (stockId) => {
  return tradingStore.portfolio?.positions?.find(p => p.stock.id === stockId)
}

const selectStock = (stock) => {
  selectedStock.value = stock
}

const handleTradeSuccess = () => {
  tradingStore.fetchPortfolio()
  tradingStore.fetchPendingOrders()
}

onMounted(() => {
  tradingStore.fetchStocks()
  tradingStore.fetchPortfolio()
  socketStore.connect()
})

onUnmounted(() => {
  socketStore.disconnect()
})
</script>

<style scoped>
.realtime-market {
  padding: 20px;
}

.page-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
}

.market-table {
  background: rgba(26, 26, 46, 0.6);
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.1);
  padding: 20px;
}

.stock-symbol {
  font-weight: bold;
  color: #00d4ff;
}

.stock-name {
  font-size: 12px;
  color: #888;
}

.price {
  font-family: 'Courier New', monospace;
  font-weight: bold;
  font-size: 16px;
}

.up { color: #00d4ff; }
.down { color: #ff4757; }

.mini-chart {
  height: 30px;
  width: 100%;
}

.select-hint {
  background: rgba(26, 26, 46, 0.6);
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.1);
  padding: 40px;
}

:deep(.el-table) {
  background: transparent;
}

:deep(.el-table th),
:deep(.el-table tr) {
  background: transparent;
  color: #fff;
}

:deep(.el-table--enable-row-hover .el-table__body tr:hover > td) {
  background: rgba(0,212,255,0.1);
}
</style>