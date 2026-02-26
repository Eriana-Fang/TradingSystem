<template>
  <div class="advanced-trade-panel">
    <el-tabs v-model="activeTab" type="border-card">
      <!-- 市价单 -->
      <el-tab-pane label="市价交易" name="market">
        <div class="trade-form">
          <div class="current-price-display">
            <span class="label">当前价格</span>
            <span class="price" :class="priceClass">
              ¥{{ currentPrice }}
              <el-tag size="small" :type="priceChange >= 0 ? 'success' : 'danger'">
                {{ priceChange >= 0 ? '+' : '' }}{{ priceChangePercent }}%
              </el-tag>
            </span>
          </div>
          
          <el-form :model="marketForm" label-position="top">
            <el-form-item label="交易方向">
              <el-radio-group v-model="marketForm.side" size="large">
                <el-radio-button label="BUY" class="buy-btn">
                  <el-icon><ArrowUp /></el-icon> 买入
                </el-radio-button>
                <el-radio-button label="SELL" class="sell-btn">
                  <el-icon><ArrowDown /></el-icon> 卖出
                </el-radio-button>
              </el-radio-group>
            </el-form-item>
            
            <el-form-item label="数量">
              <el-input-number 
                v-model="marketForm.quantity" 
                :min="1" 
                :max="10000"
                :step="100"
                size="large"
                style="width: 100%"
              />
              <div class="quick-amounts">
                <el-button 
                  v-for="pct in [25, 50, 75, 100]" 
                  :key="pct"
                  size="small"
                  @click="setMaxQuantity(pct)"
                >
                  {{ pct }}%
                </el-button>
              </div>
            </el-form-item>
            
            <div class="estimate-box">
              <div class="estimate-row">
                <span>预估金额</span>
                <strong>¥{{ estimatedAmount }}</strong>
              </div>
              <div class="estimate-row">
                <span>可用资金</span>
                <span>¥{{ formatMoney(authStore.user?.balance) }}</span>
              </div>
            </div>
            
            <el-button 
              :type="marketForm.side === 'BUY' ? 'success' : 'danger'"
              size="large"
              style="width: 100%; margin-top: 20px;"
              @click="submitMarketOrder"
            >
              立即{{ marketForm.side === 'BUY' ? '买入' : '卖出' }}
            </el-button>
          </el-form>
        </div>
      </el-tab-pane>
      
      <!-- 限价单 -->
      <el-tab-pane label="限价委托" name="limit">
        <el-form :model="limitForm" label-position="top">
          <el-form-item label="交易方向">
            <el-radio-group v-model="limitForm.side" size="large">
              <el-radio-button label="BUY" class="buy-btn">买入</el-radio-button>
              <el-radio-button label="SELL" class="sell-btn">卖出</el-radio-button>
            </el-radio-group>
          </el-form-item>
          
          <el-form-item label="委托价格">
            <el-input-number 
              v-model="limitForm.limitPrice" 
              :precision="2"
              :step="0.01"
              :min="0.01"
              size="large"
              style="width: 100%"
            >
              <template #append>
                <el-button @click="setLimitPrice('current')">当前价</el-button>
                <el-button @click="setLimitPrice('up1')">+1%</el-button>
                <el-button @click="setLimitPrice('down1')">-1%</el-button>
              </template>
            </el-input-number>
          </el-form-item>
          
          <el-form-item label="数量">
            <el-input-number 
              v-model="limitForm.quantity" 
              :min="1"
              size="large"
              style="width: 100%"
            />
          </el-form-item>
          
          <div class="condition-tips">
            <el-alert 
              :title="limitTip"
              :type="limitForm.side === 'BUY' ? 'success' : 'warning'"
              :closable="false"
              show-icon
            />
          </div>
          
          <el-button 
            type="primary"
            size="large"
            style="width: 100%; margin-top: 20px;"
            @click="submitLimitOrder"
          >
            提交限价单
          </el-button>
        </el-form>
      </el-tab-pane>
      
      <!-- 止损单 -->
      <el-tab-pane label="止盈止损" name="stop">
        <el-form :model="stopForm" label-position="top">
          <el-form-item label="交易方向">
            <el-radio-group v-model="stopForm.side" size="large">
              <el-radio-button label="SELL" class="sell-btn">止损卖出</el-radio-button>
              <el-radio-button label="BUY" class="buy-btn">追涨买入</el-radio-button>
            </el-radio-group>
          </el-form-item>
          
          <el-form-item label="触发价格">
            <el-input-number 
              v-model="stopForm.stopPrice" 
              :precision="2"
              :step="0.01"
              size="large"
              style="width: 100%"
            >
              <template #append>
                <el-button @click="setStopPrice('loss5')">-5%</el-button>
                <el-button @click="setStopPrice('profit10')">+10%</el-button>
              </template>
            </el-input-number>
            <div class="stop-hint">
              {{ stopForm.side === 'SELL' ? '价格跌至该价位时自动卖出' : '价格涨至该价位时自动买入' }}
            </div>
          </el-form-item>
          
          <el-form-item label="数量">
            <el-input-number 
              v-model="stopForm.quantity" 
              :min="1"
              size="large"
              style="width: 100%"
            />
          </el-form-item>
          
          <el-button 
            :type="stopForm.side === 'SELL' ? 'danger' : 'success'"
            size="large"
            style="width: 100%; margin-top: 20px;"
            @click="submitStopOrder"
          >
            设置{{ stopForm.side === 'SELL' ? '止损' : '追涨' }}
          </el-button>
        </el-form>
      </el-tab-pane>
    </el-tabs>
    
    <!-- 待执行订单列表 -->
    <div class="pending-orders" v-if="tradingStore.pendingOrders.length > 0">
      <h4>待执行订单 ({{ tradingStore.pendingOrders.length }})</h4>
      <el-table :data="tradingStore.pendingOrders" size="small">
        <el-table-column prop="stock.symbol" label="股票" width="80" />
        <el-table-column prop="order_type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="row.order_type === 'LIMIT' ? 'primary' : 'warning'">
              {{ row.order_type === 'LIMIT' ? '限价' : '止损' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="side" label="方向" width="60">
          <template #default="{ row }">
            <span :class="row.side === 'BUY' ? 'buy-text' : 'sell-text'">
              {{ row.side === 'BUY' ? '买' : '卖' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="触发条件" width="100">
          <template #default="{ row }">
            <span v-if="row.limit_price">¥{{ row.limit_price }}</span>
            <span v-else-if="row.stop_price">¥{{ row.stop_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button 
              type="danger" 
              link 
              size="small"
              @click="tradingStore.cancelOrder(row.id)"
            >
              撤销
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useTradingStore } from '../stores/trading'
import { useSocketStore } from '../stores/socket'
import { ArrowUp, ArrowDown } from '@element-plus/icons-vue'

const props = defineProps({
  stock: Object,
  position: Object  // 当前持仓
})

const emit = defineEmits(['trade-success'])

const authStore = useAuthStore()
const tradingStore = useTradingStore()
const socketStore = useSocketStore()

const activeTab = ref('market')

// 实时价格计算
const currentPrice = computed(() => {
  const update = socketStore.priceUpdates[props.stock?.id]
  return update ? update.price : props.stock?.current_price
})

const priceChange = computed(() => {
  const update = socketStore.priceUpdates[props.stock?.id]
  return update ? update.change : props.stock?.price_change
})

const priceChangePercent = computed(() => {
  const update = socketStore.priceUpdates[props.stock?.id]
  return update ? update.change_percent : props.stock?.price_change_percent
})

const priceClass = computed(() => priceChange.value >= 0 ? 'up' : 'down')

// 表单数据
const marketForm = ref({
  side: 'BUY',
  quantity: 100
})

const limitForm = ref({
  side: 'BUY',
  limitPrice: props.stock?.current_price || 0,
  quantity: 100
})

const stopForm = ref({
  side: 'SELL',
  stopPrice: (props.stock?.current_price * 0.95) || 0,  // 默认-5%
  quantity: props.position?.quantity || 100
})

// 监听股票价格变化
watch(() => props.stock, (newStock) => {
  if (newStock) {
    limitForm.value.limitPrice = newStock.current_price
    stopForm.value.stopPrice = newStock.current_price * 0.95
  }
})

// 计算预估金额
const estimatedAmount = computed(() => {
  return (marketForm.value.quantity * (currentPrice.value || 0)).toFixed(2)
})

const limitTip = computed(() => {
  if (limitForm.value.side === 'BUY') {
    return `当价格跌至 ¥${limitForm.value.limitPrice} 或以下时自动买入`
  } else {
    return `当价格涨至 ¥${limitForm.value.limitPrice} 或以上时自动卖出`
  }
})

// 方法
const formatMoney = (val) => {
  if (!val) return '0.00'
  return Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2 })
}

const setMaxQuantity = (percentage) => {
  if (marketForm.value.side === 'BUY') {
    const maxQty = Math.floor((authStore.user?.balance || 0) / currentPrice.value * percentage / 100)
    marketForm.value.quantity = maxQty
  } else {
    const maxQty = Math.floor((props.position?.quantity || 0) * percentage / 100)
    marketForm.value.quantity = maxQty
  }
}

const setLimitPrice = (type) => {
  const base = currentPrice.value
  switch(type) {
    case 'current': limitForm.value.limitPrice = base; break
    case 'up1': limitForm.value.limitPrice = (base * 1.01).toFixed(2); break
    case 'down1': limitForm.value.limitPrice = (base * 0.99).toFixed(2); break
  }
}

const setStopPrice = (type) => {
  const base = currentPrice.value
  switch(type) {
    case 'loss5': stopForm.value.stopPrice = (base * 0.95).toFixed(2); break
    case 'profit10': stopForm.value.stopPrice = (base * 1.10).toFixed(2); break
  }
}

const submitMarketOrder = async () => {
  await tradingStore.createOrder({
    stock_id: props.stock.id,
    order_type: 'MARKET',
    side: marketForm.value.side,
    quantity: marketForm.value.quantity
  })
  emit('trade-success')
}

const submitLimitOrder = async () => {
  await tradingStore.createOrder({
    stock_id: props.stock.id,
    order_type: 'LIMIT',
    side: limitForm.value.side,
    quantity: limitForm.value.quantity,
    limit_price: limitForm.value.limitPrice
  })
  emit('trade-success')
}

const submitStopOrder = async () => {
  await tradingStore.createOrder({
    stock_id: props.stock.id,
    order_type: 'STOP',
    side: stopForm.value.side,
    quantity: stopForm.value.quantity,
    stop_price: stopForm.value.stopPrice
  })
  emit('trade-success')
}

onMounted(() => {
  socketStore.connect()
  tradingStore.fetchPendingOrders()
})
</script>

<style scoped>
.advanced-trade-panel {
  background: rgba(26, 26, 46, 0.8);
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.1);
}

.trade-form {
  padding: 20px;
}

.current-price-display {
  text-align: center;
  margin-bottom: 20px;
  padding: 15px;
  background: rgba(0,0,0,0.2);
  border-radius: 8px;
}

.current-price-display .label {
  display: block;
  color: #888;
  font-size: 12px;
  margin-bottom: 5px;
}

.current-price-display .price {
  font-size: 28px;
  font-weight: bold;
  font-family: 'Courier New', monospace;
}

.up { color: #00d4ff; }
.down { color: #ff4757; }

.quick-amounts {
  margin-top: 10px;
  display: flex;
  gap: 8px;
}

.estimate-box {
  background: rgba(0,0,0,0.2);
  padding: 15px;
  border-radius: 8px;
  margin-top: 15px;
}

.estimate-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  color: #888;
}

.estimate-row:last-child {
  margin-bottom: 0;
}

.estimate-row strong {
  color: #fff;
  font-size: 18px;
}

.condition-tips {
  margin: 15px 0;
}

.stop-hint {
  font-size: 12px;
  color: #888;
  margin-top: 5px;
}

.pending-orders {
  padding: 20px;
  border-top: 1px solid rgba(255,255,255,0.1);
}

.pending-orders h4 {
  margin: 0 0 15px 0;
  color: #fff;
}

.buy-text { color: #00d4ff; }
.sell-text { color: #ff4757; }

:deep(.buy-btn) {
  --el-radio-button-checked-bg-color: #00d4ff20;
  --el-radio-button-checked-text-color: #00d4ff;
  --el-radio-button-checked-border-color: #00d4ff;
}

:deep(.sell-btn) {
  --el-radio-button-checked-bg-color: #ff475720;
  --el-radio-button-checked-text-color: #ff4757;
  --el-radio-button-checked-border-color: #ff4757;
}
</style>