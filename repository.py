from model import Shipment
from exceptions import (
    ShipmentNotFoundError,
    DuplicateShipmentError
)
class ShipmentRepository:
    def __init__(self):
        self.shipments_db: dict[str, Shipment] = {}
    def add(self, shipment: Shipment) -> Shipment:
        if shipment.load_id in self.shipments_db:
            raise DuplicateShipmentError(f"Shipment {shipment.load_id} exists")
        # Creating a deep copy ensures the stored values are intact even after modification
        # Example 
        # shipment1.status = "Delivered" & shipment1.weight = 3000 could modify our existing business logic
        # Copy on entry
        self.shipments_db[shipment.load_id] = shipment.model_copy(deep=True)
        return shipment
    def get(self, load_id: str) -> Shipment | None:
        if load_id not in self.shipments_db:
            return None
        # Copy on exit
        return self.shipments_db[load_id].model_copy(deep=True)
    def exists(self, load_id: str) -> bool:
        if load_id in self.shipments_db:
            return True
        else:
            return False
    def get_all(self) -> list[Shipment]:
        loads = self.shipments_db.values()
        # Grabbing a copy for each load
        available_loads = [load.model_copy(deep=True) for load in loads]
        return available_loads
    def get_by_status(self, status: str) -> list[Shipment]:
        loads = self.get_all()
        available_loads = [load for load in loads if load.status == status]
        return available_loads
    def get_by_customer(self, customer_id: str) -> list[Shipment]:
        loads = self.get_all()
        available_loads = [load for load in loads if load.customer_id == customer_id]
        return available_loads            
    def update(self, shipment: Shipment) -> Shipment:
        if shipment.load_id not in self.shipments_db:
            raise ShipmentNotFoundError(f"Load {shipment.load_id} does not exist and cannot be updated")
        self.shipments_db[shipment.load_id] = shipment.model_copy(deep=True)
        return shipment        
        