<template>
  <div class="dashboard">
    <h1 class="page-title">资产概览</h1>
    
    <el-row :gutter="20" class="stats-row">
      <el-col :span="8">
        <div class="stat-card">
          <div class="stat-label">总资产</div>
          <div class="stat-value highlight">¥{{ formatMoney(portfolio?.total_assets) }}</div>
          <div class="stat-change" :class="getProfitClass(totalProfit)">
            {{ totalProfit >= 0 ? '+' : '' }}{{ formatMoney(totalProfit) }}
          </div>
        </div>
      </el-col>
      
      <el-col :span="8">
        <div class="stat-card">
          <div class="stat-label">可用资金</div>
          <div class="stat-value">¥{{ formatMoney(portfolio?.balance) }}</div>
          <div class="stat-desc">可立即交易</div>
        </div>
      </el-col>
      
      <el-col :span="8">
        <div class="stat-card">
          <div class="stat-label">持仓市值</div>
          <div class="stat-value">¥{{ formatMoney(portfolio?.total_value) }}</div>
          <div class="stat-desc">{{ portfolio?.positions?.length || 0 }} 只股票</div>
        </div>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="16">
        <div class="chart-card">
          <div class="card-header">
            <h3>资产分布</h3>
          </div>
          <v-chart class="chart" :option="pieOption" autoresize />
        </div>
      </el-col>
      
      <el-col :span="8">
        <div class="chart-card">
          <div class="card-header">
            <h3>快速交易</h3>
          </div>
          <div class="quick-trade">
            <el-select v-model="selectedStock" placeholder="选择股票" size="large" style="width: 100%; margin-bottom: 15px;">
              <el-option 
                v-for="stock in stocks" 
                :key="stock.id" 
                :label="`${stock.symbol} - ${stock.name}`" 
                :value="stock"
              />
            </el-select>
            
            <div v-if="selectedStock" class="stock-info">
              <div class="current-price">
                当前价格: <span class="price">¥{{ selectedStock.current_price }}</span>
                <span :class="selectedStock.price_change >= 0 ? 'up' : 'down'">
                  {{ selectedStock.price_change >= 0 ? '+' : '' }}{{ selectedStock.price_change_percent }}%
                </span>
              </div>
            </div>
            
            <el-input-number 
              v-model="tradeQuantity" 
              :min="1" 
              :max="1000"
              size="large"
              style="width: 100%; margin-bottom: 15px;"
              placeholder="数量"
            />
            
            <div class="trade-buttons">
              <el-button type="success" size="large" @click="handleBuy" :disabled="!selectedStock">
                买入
              </el-button>
              <el-button type="danger" size="large" @click="handleSell" :disabled="!selectedStock">
                卖出
              </el-button>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <div class="recent-transactions" style="margin-top: 20px;">
      <div class="card-header">
        <h3>最近交易</h3>
        <router-link to="/history">查看全部</router-link>
      </div>
      <el-table :data="recentTransactions" style="width: 100%">
        <el-table-column prop="type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.type === 'BUY' ? 'success' : 'danger'">
              {{ row.type === 'BUY' ? '买入' : '卖出' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="stock.symbol" label="股票" width="100" />
        <el-table-column prop="stock.name" label="名称" />
        <el-table-column prop="quantity" label="数量" width="100" />
        <el-table-column prop="price" label="价格" width="120">
          <template #default="{ row }">
            ¥{{ row.price }}
          </template>
        </el-table-column>
        <el-table-column prop="total_amount" label="总金额" width="150">
          <template #default="{ row }">
            ¥{{ row.total_amount }}
          </template>
        </el-table-column>
        <el-table-column prop="timestamp" label="时间" width="180">
          <template #default="{ row }">
            {{ new Date(row.timestamp).toLocaleString() }}
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { PieChart } from 'echarts/charts'
import { TooltipComponent, LegendComponent } from 'echarts/components'
import VChart from 'vue-echarts'
import { useTradingStore } from '../stores/trading'
import { ElMessageBox } from 'element-plus'

use([CanvasRenderer, PieChart, TooltipComponent, LegendComponent])

const tradingStore = useTradingStore()
const selectedStock = ref(null)
const tradeQuantity = ref(100)

onMounted(() => {
  tradingStore.fetchPortfolio()
  tradingStore.fetchStocks()
  tradingStore.fetchTransactions()
})

const portfolio = computed(() => tradingStore.portfolio)
const stocks = computed(() => tradingStore.stocks)
const recentTransactions = computed(() => tradingStore.transactions.items?.slice(0, 5) || [])

const totalProfit = computed(() => {
  if (!portfolio.value?.positions) return 0
  return portfolio.value.positions.reduce((sum, pos) => sum + pos.profit_loss, 0)
})

const pieOption = computed(() => {
  const positions = portfolio.value?.positions || []
  const balance = portfolio.value?.balance || 0
  
  const data = [
    { value: balance, name: '现金' },
    ...positions.map(p => ({
      value: p.current_value,
      name: p.stock.symbol
    }))
  ]
  
  return {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: ¥{c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center',
      textStyle: { color: '#fff' }
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 10,
        borderColor: '#1a1a2e',
        borderWidth: 2
      },
      label: { show: false },
      data
    }]
  }
})

const formatMoney = (value) => {
  if (!value) return '0.00'
  return value.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const getProfitClass = (val) => val >= 0 ? 'profit' : 'loss'

const handleBuy = async () => {
  if (!selectedStock.value || !tradeQuantity.value) return
  
  try {
    await ElMessageBox.confirm(
      `确认买入 ${selectedStock.value.name} ${tradeQuantity.value} 股？`,
      '确认交易',
      { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
    )
    await tradingStore.buyStock(selectedStock.value.id, tradeQuantity.value)
    selectedStock.value = null
    tradeQuantity.value = 100
  } catch {}
}

const handleSell = async () => {
  if (!selectedStock.value || !tradeQuantity.value) return
  
  try {
    await ElMessageBox.confirm(
      `确认卖出 ${selectedStock.value.name} ${tradeQuantity.value} 股？`,
      '确认交易',
      { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
    )
    await tradingStore.sellStock(selectedStock.value.id, tradeQuantity.value)
    selectedStock.value = null
    tradeQuantity.value = 100
  } catch {}
}
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 20px;
  color: #fff;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  background: rgba(26, 26, 46, 0.6);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 12px;
  padding: 24px;
}

.stat-label {
  color: #888;
  font-size: 14px;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #fff;
  font-family: 'Courier New', monospace;
}

.stat-value.highlight {
  background: linear-gradient(135deg, #00d4ff, #9d00ff);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.stat-change {
  margin-top: 8px;
  font-size: 14px;
  font-weight: 500;
}

.stat-change.profit { color: #00d4ff; }
.stat-change.loss { color: #ff4757; }

.stat-desc {
  margin-top: 8px;
  font-size: 12px;
  color: #666;
}

.chart-card {
  background: rgba(26, 26, 46, 0.6);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 12px;
  padding: 20px;
  height: 400px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h3 {
  margin: 0;
  font-size: 16px;
  color: #fff;
}

.card-header a {
  color: #00d4ff;
  font-size: 14px;
  text-decoration: none;
}

.chart {
  height: 320px;
}

.quick-trade {
  padding: 20px 0;
}

.stock-info {
  margin-bottom: 15px;
  padding: 12px;
  background: rgba(0,0,0,0.2);
  border-radius: 8px;
}

.current-price {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: #888;
}

.current-price .price {
  font-size: 20px;
  font-weight: bold;
  color: #fff;
}

.up { color: #00d4ff; }
.down { color: #ff4757; }

.trade-buttons {
  display: flex;
  gap: 10px;
}

.trade-buttons .el-button {
  flex: 1;
}

.recent-transactions {
  background: rgba(26, 26, 46, 0.6);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 12px;
  padding: 20px;
}

:deep(.el-table) {
  background: transparent;
}

:deep(.el-table th),
:deep(.el-table tr) {
  background: transparent;
  color: #fff;
}

:deep(.el-table td) {
  border-bottom: 1px solid rgba(255,255,255,0.05);
}
</style>