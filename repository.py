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
        self.shipments_db[shipment.load_id] = shipment
        return shipment
    def get(self, load_id: str) -> Shipment | None:
        if load_id not in self.shipments_db:
            return None
        return self.shipments_db[load_id]
    def exists(self, load_id: str) -> bool:
        if load_id in self.shipments_db:
            return True
        else:
            return False
    def get_all(self) -> list[Shipment]:
        loads = self.shipments_db.values() 
        return list(loads)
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
        self.shipments_db[shipment.load_id] = shipment
        return shipment        
        
if __name__ == "__main__":    
    repository = ShipmentRepository()
    load = Shipment(
        load_id="SHP001",
        customer_id="CUST001",
        origin="London",
        destination="Leicester",
        weight=1500
    )
    load2 = Shipment(
        load_id="SHP002",
        customer_id="CUST002",
        origin="Middlesborough",
        destination="Birmingham",
        weight=500
    )
    try:
        test_load = repository.add(load)
        test_load_2 = repository.add(load2)
        print(test_load)
        duplicate_output = repository.add(load)
    except DuplicateShipmentError as error:
        print(error)
    retrieve_load = repository.get(test_load.load_id)
    print(retrieve_load)
    retrieve_inexistent_load = repository.get("SHP004")
    print(retrieve_inexistent_load)
    retrieve_exists = repository.exists("SHP011")
    print(retrieve_exists)
            
    get_output = repository.get_all()
    get_status = repository.get_by_status("Booked")
    get_customer = repository.get_by_customer("CUST006")
    print(get_customer)

    load_dup = Shipment(
        load_id="SHP009",
        customer_id="CUST007",
        origin="Stoke",
        destination="West Brom",
        weight=800
    )
    updated_load = Shipment(
    load_id="SHP001",
    customer_id="CUST001",
    origin="London",
    destination="Manchester",
    weight=2000,
    status="Tendered"
    )
    result = repository.update(updated_load)
    print(result)
    retrieve_count = repository.get("SHP001")
    
    print(f"Count:\n{retrieve_count}")
    try:
        load_update = repository.update(load_dup)
        print(load_update)
    except ShipmentNotFoundError as error:
        print(error)
        
    print(len(repository.shipments_db))