import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const API_URL = 'http://localhost:5000/api'

export const useTradingStore = defineStore('trading', () => {
  const stocks = ref([])
  const portfolio = ref(null)
  const transactions = ref([])
  const loading = ref(false)
  
  const fetchStocks = async () => {
    try {
      const response = await axios.get(`${API_URL}/stocks`)
      stocks.value = response.data
    } catch (error) {
      ElMessage.error('获取股票列表失败')
    }
  }
  
  const fetchPortfolio = async () => {
    try {
      const response = await axios.get(`${API_URL}/portfolio`)
      portfolio.value = response.data
    } catch (error) {
      ElMessage.error('获取持仓失败')
    }
  }
  
  const fetchTransactions = async (page = 1) => {
    try {
      const response = await axios.get(`${API_URL}/transactions?page=${page}`)
      transactions.value = response.data
    } catch (error) {
      ElMessage.error('获取交易记录失败')
    }
  }
  
  const buyStock = async (stockId, quantity) => {
    try {
      const response = await axios.post(`${API_URL}/trade/buy`, {
        stock_id: stockId,
        quantity: parseInt(quantity)
      })
      ElMessage.success('买入成功')
      await fetchPortfolio()
      return response.data
    } catch (error) {
      ElMessage.error(error.response?.data?.error || '买入失败')
      throw error
    }
  }
  
  const sellStock = async (stockId, quantity) => {
    try {
      const response = await axios.post(`${API_URL}/trade/sell`, {
        stock_id: stockId,
        quantity: parseInt(quantity)
      })
      ElMessage.success('卖出成功')
      await fetchPortfolio()
      return response.data
    } catch (error) {
      ElMessage.error(error.response?.data?.error || '卖出失败')
      throw error
    }
  }
  
  return {
    stocks,
    portfolio,
    transactions,
    loading,
    fetchStocks,
    fetchPortfolio,
    fetchTransactions,
    buyStock,
    sellStock
  }
})