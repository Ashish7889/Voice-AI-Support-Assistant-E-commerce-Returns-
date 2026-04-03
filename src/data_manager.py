import json
import os
from typing import List, Dict, Any, Optional

class DataManager:
    def __init__(self, orders_path: str = "data/orders.json", policies_path: str = "data/policies.json"):
        self.orders_path = orders_path
        self.policies_path = policies_path
        self.orders = self._load_json(orders_path)
        self.policies = self._load_json(policies_path)

    def _load_json(self, path: str) -> Any:
        if not os.path.exists(path):
            return {}
        with open(path, 'r') as f:
            return json.load(f)

    def get_user_orders(self, user_id: str) -> List[Dict[str, Any]]:
        return [order for order in self.orders if order.get("user_id") == user_id]

    def get_order_by_id(self, order_id: str) -> Optional[Dict[str, Any]]:
        for order in self.orders:
            if order.get("order_id") == order_id:
                return order
        return None

    def get_policies(self) -> Dict[str, Any]:
        return self.policies

    def get_grounding_context(self, user_id: str) -> str:
        user_orders = self.get_user_orders(user_id)
        context = "### USER ORDERS\n"
        if not user_orders:
            context += "No orders found for this user.\n"
        else:
            context += json.dumps(user_orders, indent=2) + "\n"
        
        context += "\n### STORE POLICIES\n"
        context += json.dumps(self.policies, indent=2)
        return context
