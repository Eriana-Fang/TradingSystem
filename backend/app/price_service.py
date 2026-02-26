import random
import threading
import time
from decimal import Decimal
from .models import db, Stock, Order, Transaction, Portfolio
from . import socketio

class PriceEngine:
    """价格引擎：模拟实时价格波动"""
    
    def __init__(self):
        self.running = False
        self.thread = None
        self.volatility = 0.002  # 波动率 0.2%
        
    def start(self):
        """启动价格更新线程"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._update_loop)
            self.thread.daemon = True
            self.thread.start()
            print("✅ 价格引擎已启动")
    
    def stop(self):
        """停止价格更新"""
        self.running = False
        if self.thread:
            self.thread.join()
    
    def _update_loop(self):
        """价格更新主循环 - 每2秒更新一次"""
        while self.running:
            try:
                with db.app.app_context():
                    self._update_prices()
                    self._check_conditional_orders()
                time.sleep(2)
            except Exception as e:
                print(f"价格更新错误: {e}")
                time.sleep(5)
    
    def _update_prices(self):
        """更新所有股票价格"""
        stocks = Stock.query.all()
        updates = []
        
        for stock in stocks:
            # 随机游走模型
            change_percent = random.gauss(0, self.volatility)
            old_price = float(stock.current_price)
            new_price = old_price * (1 + change_percent)
            
            # 限制单日涨跌幅 ±10%
            day_open = old_price * 0.9  # 假设开盘价
            if new_price > day_open * 1.1:
                new_price = day_open * 1.1
            elif new_price < day_open * 0.9:
                new_price = day_open * 0.9
            
            # 更新数据库
            stock.current_price = Decimal(str(round(new_price, 2)))
            stock.price_change = Decimal(str(round(new_price - old_price, 2)))
            stock.price_change_percent = Decimal(str(round(change_percent * 100, 2)))
            
            updates.append({
                'id': stock.id,
                'symbol': stock.symbol,
                'price': float(stock.current_price),
                'change': float(stock.price_change),
                'change_percent': float(stock.price_change_percent)
            })
        
        db.session.commit()
        
        # 通过WebSocket广播价格更新
        socketio.emit('price_update', {'stocks': updates}, namespace='/market')
    
    def _check_conditional_orders(self):
        """检查并触发条件单"""
        # 获取所有待执行的限价单和止损单
        pending_orders = Order.query.filter(
            Order.status == 'PENDING',
            Order.order_type.in_(['LIMIT', 'STOP'])
        ).all()
        
        for order in pending_orders:
            stock = Stock.query.get(order.stock_id)
            current_price = float(stock.current_price)
            
            should_execute = False
            
            if order.order_type == 'LIMIT':
                # 限价单：买入时价格<=限价，卖出时价格>=限价
                if order.side == 'BUY' and current_price <= float(order.limit_price):
                    should_execute = True
                elif order.side == 'SELL' and current_price >= float(order.limit_price):
                    should_execute = True
            
            elif order.order_type == 'STOP':
                # 止损单：买入止损（突破追涨）或卖出止损（下跌止损）
                if order.side == 'BUY' and current_price >= float(order.stop_price):
                    should_execute = True  # 突破买入
                elif order.side == 'SELL' and current_price <= float(order.stop_price):
                    should_execute = True  # 止损卖出
            
            if should_execute:
                self._execute_order(order, stock)
    
    def _execute_order(self, order, stock):
        """执行订单"""
        try:
            from .auth import verify_password  # 避免循环导入
            
            user = order.user
            total_amount = Decimal(str(stock.current_price)) * order.quantity
            
            if order.side == 'BUY':
                # 检查余额
                if Decimal(user.balance) < total_amount:
                    order.status = 'FAILED'
                    order.reason = '余额不足'
                    db.session.commit()
                    return
                
                # 扣款
                user.balance = Decimal(user.balance) - total_amount
                
                # 更新持仓
                portfolio = Portfolio.query.filter_by(
                    user_id=user.id, 
                    stock_id=stock.id
                ).first()
                
                if portfolio:
                    old_cost = Decimal(portfolio.avg_cost) * portfolio.quantity
                    new_cost = total_amount
                    total_qty = portfolio.quantity + order.quantity
                    portfolio.avg_cost = (old_cost + new_cost) / total_qty
                    portfolio.quantity = total_qty
                else:
                    portfolio = Portfolio(
                        user_id=user.id,
                        stock_id=stock.id,
                        quantity=order.quantity,
                        avg_cost=stock.current_price
                    )
                    db.session.add(portfolio)
            
            else:  # SELL
                # 检查持仓
                portfolio = Portfolio.query.filter_by(
                    user_id=user.id,
                    stock_id=stock.id
                ).first()
                
                if not portfolio or portfolio.quantity < order.quantity:
                    order.status = 'FAILED'
                    order.reason = '持仓不足'
                    db.session.commit()
                    return
                
                # 到账
                user.balance = Decimal(user.balance) + total_amount
                
                # 更新持仓
                portfolio.quantity -= order.quantity
                if portfolio.quantity == 0:
                    db.session.delete(portfolio)
            
            # 创建交易记录
            transaction = Transaction(
                user_id=user.id,
                stock_id=stock.id,
                type=order.side,
                quantity=order.quantity,
                price=stock.current_price,
                total_amount=total_amount
            )
            db.session.add(transaction)
            
            # 更新订单状态
            order.status = 'FILLED'
            order.executed_price = stock.current_price
            order.executed_at = db.func.now()
            
            db.session.commit()
            
            # 通知用户
            socketio.emit('order_filled', {
                'order_id': order.id,
                'type': order.side,
                'stock': stock.symbol,
                'price': float(stock.current_price),
                'quantity': order.quantity
            }, room=f'user_{user.id}', namespace='/market')
            
            print(f"✅ 订单执行: {order.side} {stock.symbol} @ {stock.current_price}")
            
        except Exception as e:
            order.status = 'FAILED'
            order.reason = str(e)
            db.session.commit()
            print(f"❌ 订单执行失败: {e}")

# 全局价格引擎实例
price_engine = PriceEngine()