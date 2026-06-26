import logging
from typing import List, Tuple

logger = logging.getLogger(__name__)


class GrabStrategy:
    """抢票策略"""

    @staticmethod
    def smart_seat_selection(available_seats: List[Tuple[int, int]], preferences: dict = None) -> Tuple[int, int]:
        """
        智能选座算法
        
        Args:
            available_seats: 可用座位列表 [(row, col), ...]
            preferences: 偏好设置 {'prefer_center': True, 'prefer_front': True}
            
        Returns:
            选择的座位坐标
        """
        if not available_seats:
            return None
        
        if preferences is None:
            preferences = {}
        
        # 默认优先选择舞台正前方、靠前的中间位置
        prefer_center = preferences.get('prefer_center', True)
        prefer_front = preferences.get('prefer_front', True)
        
        # 按照偏好排序
        def score_seat(seat):
            row, col = seat
            score = 0
            
            # 优先选择靠前的行
            if prefer_front:
                score += (100 - row)  # 行号越小越靠前
            
            # 优先选择中间的列
            if prefer_center:
                # 假设总列数为20
                center_distance = abs(col - 10)
                score += (20 - center_distance)  # 距离中心越近越好
            
            return score
        
        best_seat = max(available_seats, key=score_seat)
        logger.info(f"智能选座: {best_seat}")
        return best_seat

    @staticmethod
    def select_best_price_level(available_prices: List[dict], budget: float = None) -> dict:
        """
        选择最佳票价
        
        Args:
            available_prices: 可用票价列表 [{'level': '中票', 'price': 388}, ...]
            budget: 预算（可选）
            
        Returns:
            选择的票价
        """
        if not available_prices:
            return None
        
        if budget:
            # 在预算内选择最贵的
            valid_prices = [p for p in available_prices if p['price'] <= budget]
            if valid_prices:
                return max(valid_prices, key=lambda x: x['price'])
        
        # 默认选择中等价位
        sorted_prices = sorted(available_prices, key=lambda x: x['price'])
        mid_index = len(sorted_prices) // 2
        selected = sorted_prices[mid_index]
        logger.info(f"选择票价: {selected}")
        return selected

    @staticmethod
    def calculate_wait_time(release_time: str, current_time: str) -> int:
        """
        计算距离开售还需等待的时间
        
        Args:
            release_time: 开售时间 (格式: "14:00:00")
            current_time: 当前时间 (格式: "13:59:50")
            
        Returns:
            等待时间（秒）
        """
        from datetime import datetime
        
        release = datetime.strptime(release_time, "%H:%M:%S")
        current = datetime.strptime(current_time, "%H:%M:%S")
        
        delta = (release - current).total_seconds()
        return max(0, int(delta))
