<template>
  <div class="market">
    <h1 class="page-title">市场行情</h1>
    
    <el-table :data="stocks" style="width: 100%" v-loading="loading">
      <el-table-column prop="symbol" label="代码" width="100" sortable>
        <template #default="{ row }">
          <span class="stock-symbol">{{ row.symbol }}</span>
        </template>
      </el-table-column>
      
      <el-table-column prop="name" label="名称" />
      
      <el-table-column prop="current_price" label="最新价" width="120" sortable>
        <template #default="{ row }">
          <span class="price">¥{{ row.current_price }}</span>
        </template>
      </el-table-column>
      
      <el-table-column prop="price_change" label="涨跌额" width="120" sortable>
        <template #default="{ row }">
          <span :class="row.price_change >= 0 ? 'up' : 'down'">
            {{ row.price_change >= 0 ? '+' : '' }}{{ row.price_change }}
          </span>
        </template>
      </el-table-column>
      
      <el-table-column prop="price_change_percent" label="涨跌幅" width="120" sortable>
        <template #default="{ row }">
          <span :class="row.price_change_percent >= 0 ? 'up' : 'down'">
            {{ row.price_change_percent >= 0 ? '+' : '' }}{{ row.price_change_percent }}%
          </span>
        </template>
      </el-table-column>
      
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" size="small" @click="openTrade(row, 'buy')">买入</el-button>
          <el-button type="danger" size="small" @click="openTrade(row, 'sell')">卖出</el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <el-dialog v-model="tradeDialog.visible" :title="tradeDialog.type === 'buy' ? '买入股票' : '卖出股票'" width="400px">
      <div class="trade-info">
        <div class="info-row">
          <span>股票:</span>
          <strong>{{ tradeDialog.stock?.name }} ({{ tradeDialog.stock?.symbol }})</strong>
        </div>
        <div class="info-row">
          <span>当前价格:</span>
          <strong class="price">¥{{ tradeDialog.stock?.current_price }}</strong>
        </div>
      </div>
      
      <el-form :model="tradeForm" label-width="80px">
        <el-form-item label="数量">
          <el-input-number v-model="tradeForm.quantity" :min="1" :max="10000" style="width: 100%;" />
        </el-form-item>
        <el-form-item label="预估金额">
          <div class="estimate">
            ¥{{ (tradeForm.quantity * (tradeDialog.stock?.current_price || 0)).toFixed(2) }}
          </div>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="tradeDialog.visible = false">取消</el-button>
        <el-button 
          :type="tradeDialog.type === 'buy' ? 'success' : 'danger'" 
          @click="confirmTrade"
        >
          确认{{ tradeDialog.type === 'buy' ? '买入' : '卖出' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useTradingStore } from '../stores/trading'
import { ElMessage } from 'element-plus'

const tradingStore = useTradingStore()
const loading = ref(false)
const stocks = ref([])

const tradeDialog = ref({
  visible: false,
  type: 'buy',
  stock: null
})

const tradeForm = ref({
  quantity: 100
})

onMounted(async () => {
  loading.value = true
  await tradingStore.fetchStocks()
  stocks.value = tradingStore.stocks
  loading.value = false
})

const openTrade = (stock, type) => {
  tradeDialog.value = {
    visible: true,
    type,
    stock
  }
  tradeForm.value.quantity = 100
}

const confirmTrade = async () => {
  try {
    if (tradeDialog.value.type === 'buy') {
      await tradingStore.buyStock(tradeDialog.value.stock.id, tradeForm.value.quantity)
    } else {
      await tradingStore.sellStock(tradeDialog.value.stock.id, tradeForm.value.quantity)
    }
    tradeDialog.value.visible = false
  } catch (error) {
    // 错误已在store中处理
  }
}
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 20px;
  color: #fff;
}

.stock-symbol {
  font-weight: bold;
  color: #00d4ff;
}

.price {
  font-family: 'Courier New', monospace;
  font-weight: bold;
}

.up { color: #00d4ff; }
.down { color: #ff4757; }

.trade-info {
  background: rgba(0,0,0,0.2);
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 12px;
  color: #888;
}

.info-row:last-child {
  margin-bottom: 0;
}

.info-row strong {
  color: #fff;
}

.estimate {
  font-size: 20px;
  font-weight: bold;
  color: #00d4ff;
  font-family: 'Courier New', monospace;
}

:deep(.el-table) {
  background: rgba(26, 26, 46, 0.6);
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.1);
}

:deep(.el-table th),
:deep(.el-table tr) {
  background: transparent;
  color: #fff;
}
</style>