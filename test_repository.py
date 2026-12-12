import pytest
from model import Shipment
from exceptions import DuplicateShipmentError, ShipmentNotFoundError, InvalidInitialStatusError
from repository import ShipmentRepository
@pytest.fixture
def repository():
    return ShipmentRepository()

@pytest.fixture
def shipment():
    return Shipment(
        load_id="SHP001",
        customer_id="CUST001",
        origin="Amsterdam",
        destination="Genk",
        weight=1500
    )
@pytest.fixture
def shipment_template():
    def factory(load_id="SHP001", customer_id="CUST001", origin="Amsterdam", destination="Genk", weight=1500, status="Ordered"):
        return Shipment(
            load_id=load_id,
            customer_id=customer_id,
            origin=origin,
            destination=destination,
            weight=weight,
            status=status
        )
    return factory
def test_add_shipment(shipment, repository):
    load = repository.add(shipment)
    assert isinstance(load, Shipment)
    assert len(repository.get_all()) == 1
    assert repository.get(shipment.load_id) == shipment

def test_duplicate_shipment(shipment, repository):
    load = repository.add(shipment)
    with pytest.raises(DuplicateShipmentError):
        repository.add(load)
    assert len(repository.get_all()) == 1
    
def test_get_shipment(shipment, repository):
    load = repository.add(shipment)
    retrieve = repository.get(load.load_id)
    assert isinstance(retrieve, Shipment)
    assert load == retrieve
    
def test_get_nonexistent_shipment(shipment, repository):
    repository.add(shipment)
    fake_load = repository.get("SHP999")
    assert len(repository.get_all()) == 1
    assert fake_load is None
    
def test_exists(shipment, repository):
    load = repository.add(shipment)
    repository.get("SHP999")
    assert repository.exists(load.load_id)
    assert not repository.exists("SHP999")
    
def test_get_by_status(shipment_template, repository):
    load_one = shipment_template("SHP001", "CUST001", "Amsterdam", "Genk", 1500, "Ordered")
    repository.add(load_one)
    load_two = shipment_template("SHP002", "CUST002", "Berlin", "Paris", 2000, "Tendered")
    repository.add(load_two)
    load_three = shipment_template("SHP003", "CUST001", "Nice", "Lyon", 900, "Ordered")
    repository.add(load_three)
    load_list = repository.get_by_status("Ordered")
    assert len(load_list) == 2
    load_ids = [load.load_id for load in load_list]
    assert  load_ids == ["SHP001", "SHP003"]
    assert repository.get_by_status("Delivered") == []
    
def test_get_by_customer(shipment_template, repository):
    load_one = shipment_template("SHP001", "CUST001", "Amsterdam", "Genk", 1500, "Ordered")
    repository.add(load_one)
    load_two = shipment_template("SHP002", "CUST002", "Berlin", "Paris", 2000, "Tendered")
    repository.add(load_two)
    load_three = shipment_template("SHP003", "CUST001", "Nice", "Lyon", 900, "Ordered")
    repository.add(load_three)
    customer_loads = repository.get_by_customer("CUST001")
    assert len(customer_loads) == 2
    load_ids = [load.load_id for load in customer_loads]
    assert load_ids == ["SHP001", "SHP003"]
    assert repository.get_by_customer("CUST999") == []

def test_update_shipment(shipment_template, repository):
    test_load_one = shipment_template("SHP001", "CUST001", "Amsterdam", "Genk", 1500, "Ordered")
    load_one = repository.add(test_load_one)
    load_one_update = shipment_template("SHP001", "CUST001", "Amsterdam", "Genk", 2500, "Tendered")
    load_one_change = repository.update(load_one_update)
    assert isinstance(load_one_change, Shipment)
    stored_load = repository.get("SHP001")
    assert load_one.status == "Ordered"
    assert stored_load.status == "Tendered"
    assert stored_load.weight == 2500
    assert load_one.load_id == load_one_change.load_id
    assert len(repository.get_all()) == 1
    
def test_update_nonexistent_shipment(shipment_template, repository):
    test_load_one = shipment_template("SHP001", "CUST001", "Amsterdam", "Genk", 1500, "Ordered")
    load_one = repository.add(test_load_one)
    test_invalid_load = shipment_template("SHP999", "CUST091", "Amsterdam", "Genk", 1500, "Ordered")
    with pytest.raises(ShipmentNotFoundError):
        repository.update(test_invalid_load)
    total_loads =  repository.get_all() 
    assert not test_invalid_load in total_loads
    assert load_one in total_loads
    assert len(total_loads) == 1
        
def test_add_defensive_copy(shipment_template, repository):
    test_load_one = shipment_template("SHP001", "CUST001", "Amsterdam", "Genk", 1500, "Ordered")
    load_one = repository.add(test_load_one)
    load_one.status = "Delivered"
    load_one.weight = 3000
    retrieve = repository.get("SHP001")
    assert retrieve.status == "Ordered"
    assert retrieve.weight == 1500
    
def test_get_defensive_copy(shipment_template, repository):
    test_load_one = shipment_template("SHP001", "CUST001", "Amsterdam", "Genk", 1500, "Ordered")
    load_one = repository.add(test_load_one)
    result = repository.get("SHP001")
    result.status = "Booked"
    result.weight = 2500
    output = repository.get("SHP001")
    assert load_one.status == output.status
    assert load_one.weight == output.weight
    
def test_get_all_defensive_copy(shipment_template, repository):
    test_load_one = shipment_template("SHP001", "CUST001", "Amsterdam", "Genk", 1500, "Ordered")
    load_one = repository.add(test_load_one)
    loads_repo = repository.get_all()
    for load in loads_repo:
        load.status = "Loading"
        load.weight = 4000
    result = repository.get("SHP001")
    assert load_one.status == result.status
    assert load_one.weight == result.weight

def test_update_defensive_copy(shipment_template, repository):
    test_load_one = shipment_template("SHP001", "CUST001", "Amsterdam", "Genk", 1500, "Ordered")
    load_one = repository.add(test_load_one)
    load_one.status = "Tendered"
    load_one.weight = 2500
    tendered_update = repository.update(load_one)
    tendered_update.status = "Delivered"
    tendered_update.weight = 5000
    load = repository.get("SHP001")
    assert load.status == "Tendered"
    assert load.weight == 2500 