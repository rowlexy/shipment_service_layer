import pytest
from model import Shipment
from exceptions import (
    DuplicateShipmentError,
    InvalidInitialStatusError,
    InvalidStatusError,
    InvalidStatusTransitionError,
    ShipmentNotFoundError,
    UnauthorizedCancellationError,
)
from service import ShipmentService
from repository import ShipmentRepository


# Instead of instantiating service across all functions, we can define a fixture function
@pytest.fixture
def repository():
    return ShipmentRepository()

@pytest.fixture
def service(repository: ShipmentRepository):
    return ShipmentService(repository)

    
# We can instantiate reusable standard fixture function
@pytest.fixture
def shipment():
    return Shipment(
        load_id="SHP001",
        customer_id="CUST001",
        origin="Warsaw",
        destination="Amsterdam",
        weight=500,
        status="Ordered",
    )

# Unlike the standard fixture function, we can create a factory function
@pytest.fixture
def make_shipment():
    def factory(
        load_id,
        customer_id,
        origin="Warsaw",
        destination="Amsterdam",
        weight=500,
        status="Ordered",
    ):
        return Shipment(
            load_id=load_id,
            customer_id=customer_id,
            origin=origin,
            destination=destination,
            weight=weight,
            status=status,
        )

    return factory

def test_create_shipment(service, repository, shipment):
    result = service.create_shipments(shipment)
    assert isinstance(result, Shipment)
    assert result.load_id == shipment.load_id
    assert result.customer_id == shipment.customer_id
    assert result.status == "Ordered"
    assert repository.get(shipment.load_id) == shipment

def test_get_shipment(service, shipment):
    load = service.create_shipments(shipment)
    output = service.get_shipment(load.load_id)
    assert isinstance(output, Shipment)
    assert output.load_id == load.load_id
    assert output.customer_id == load.customer_id
    assert output == load


def test_update_shipment(service, shipment):
    load = service.create_shipments(shipment)
    load_update = service.update_shipment(load.load_id, "Tendered")
    assert isinstance(load_update, Shipment)
    assert load_update.load_id == load.load_id
    assert load_update.customer_id == load.customer_id
    assert load_update.status == "Tendered"
    get_load = service.get_shipment(load.load_id)
    assert get_load.status == "Tendered"


def test_get_all_shipments(service, make_shipment):
    shipment_10 = make_shipment("SHP010", "CUST010")
    shipment_11 = make_shipment(
        "SHP011", "CUST011", origin="Paris", destination="Faulliet", weight=800
    )
    shipment_12 = make_shipment(
        "SHP012", "CUST012", origin="Niepolomice", destination="Amsterdam", weight=2500
    )
    load_10 = service.create_shipments(shipment_10)
    load_11 = service.create_shipments(shipment_11)
    load_12 = service.create_shipments(shipment_12)
    test_shipments = service.get_all_shipments()
    assert type(test_shipments) is list
    assert len(test_shipments) == 3
    load_list = [load_10, load_11, load_12]
    for load in load_list:
        assert load in test_shipments
    for shipment in test_shipments:
        assert isinstance(shipment, Shipment)


def test_get_shipment_by_status(service, make_shipment):
    test_shipment_13 = make_shipment(
        "SHP013", "CUST013", origin="Paris", destination="Faulliet", weight=1500
    )
    test_shipment_14 = make_shipment(
        "SHP014", "CUST014", origin="Nice", destination="Amsterdam", weight=500
    )
    test_shipment_15 = make_shipment(
        "SHP015", "CUST015", origin="Genk", destination="Amsterdam", weight=1500
    )
    load_13 = service.create_shipments(test_shipment_13)
    load_14 = service.create_shipments(test_shipment_14)
    load_15 = service.create_shipments(test_shipment_15)
    load_13_update = service.update_shipment(load_13.load_id, "Tendered")
    load_14_update = service.update_shipment(load_14.load_id, "Tendered")
    tendered_loads = service.get_shipment_by_status("Tendered")
    assert type(tendered_loads) is list
    assert len(tendered_loads) == 2
    for load in tendered_loads:
        assert isinstance(load, Shipment)
        assert load.status == "Tendered"
    updated_loads = [load_13_update, load_14_update]
    for load in updated_loads:
        assert load in tendered_loads
    assert load_15 not in tendered_loads


def test_get_shipments_by_customer(service, make_shipment):
    test_shipment_16 = make_shipment(
        "SHP016", "CUST001", origin="Paris", destination="Faulliet", weight=800
    )
    test_shipment_17 = make_shipment(
        "SHP017", "CUST001", origin="Paris", destination="Faulliet", weight=800
    )
    test_shipment_18 = make_shipment(
        "SHP018", "CUST002", origin="Paris", destination="Faulliet", weight=800
    )
    load_16 = service.create_shipments(test_shipment_16)
    load_17 = service.create_shipments(test_shipment_17)
    load_18 = service.create_shipments(test_shipment_18)
    customer_001 = service.get_shipments_by_customer("CUST001")
    customer_loads_001 = [load_16, load_17]
    assert type(customer_001) is list
    assert len(customer_001) == 2
    for load in customer_001:
        assert isinstance(load, Shipment)
        assert load.customer_id == "CUST001"
    for loads_001 in customer_loads_001:
        assert loads_001 in customer_001
    assert load_18 not in customer_001


def test_cancel_shipment(service, repository, shipment):
    load_19 = service.create_shipments(shipment)
    cancel_load_19 = service.cancel_shipment(load_19.load_id, "internal")
    assert isinstance(cancel_load_19, Shipment)
    assert cancel_load_19.load_id == load_19.load_id
    assert cancel_load_19.customer_id == load_19.customer_id
    assert cancel_load_19.status == "Cancelled"
    retrieve_load_19 = service.get_shipment(cancel_load_19.load_id)
    assert retrieve_load_19.status == "Cancelled"
    assert repository.exists(retrieve_load_19.load_id)

def test_duplicate_shipment(service, repository, shipment):
    load_50 = service.create_shipments(shipment)
    with pytest.raises(DuplicateShipmentError):
        service.create_shipments(shipment)
    assert len(repository.get_all()) == 1
    assert repository.exists(load_50.load_id)


def test_invalid_initial_status(service, repository, make_shipment):
    shipment_51 = make_shipment(
        "SHP051", "CUST051", origin="London", destination="Faulliet", weight=1800, status="Booked",
    )
    with pytest.raises(InvalidInitialStatusError):
        service.create_shipments(shipment_51)
    assert repository.get_all() == []
    assert not repository.exists(shipment_51.load_id)


def test_shipment_not_found(service, repository, make_shipment):
    shipment_52 = make_shipment(
        "SHP052", "CUST051", origin="Verrebroek", destination="Faulliet", weight=1800
    )
    load_52 = service.create_shipments(shipment_52)
    with pytest.raises(ShipmentNotFoundError):
        service.get_shipment("SHP999")
    assert len(repository.get_all()) == 1
    assert repository.exists(load_52.load_id)


def test_invalid_status_transition(service, repository, make_shipment):
    shipment_53 = make_shipment(
        "SHP053", "CUST051", origin="Verrebroek", destination="Faulliet", weight=1800
    )
    load_53 = service.create_shipments(shipment_53)
    with pytest.raises(InvalidStatusTransitionError):
        service.update_shipment(load_53.load_id, "Delivered")
    retrieve_load_53 = service.get_shipment(load_53.load_id)
    assert retrieve_load_53.status == "Ordered"
    assert len(repository.get_all()) == 1


def test_invalid_status(service, repository, make_shipment):
    shipment_54 = make_shipment(
        "SHP054", "CUST054", origin="Paris", destination="Faulliet", weight=800
    )
    load_54 = service.create_shipments(shipment_54)
    with pytest.raises(InvalidStatusError):
        service.get_shipment_by_status("Sealed")
    assert len(repository.get_all()) == 1
    assert load_54.status == "Ordered"


def test_unauthorized_cancellation(service, repository, shipment):
    load_54 = service.create_shipments(shipment)
    with pytest.raises(UnauthorizedCancellationError):
        service.cancel_shipment(load_54.load_id, "external")
    get_load_54 = service.get_shipment(load_54.load_id)
    assert get_load_54.status == "Ordered"
    assert len(repository.get_all()) == 1

    
@pytest.mark.parametrize("weight", [500, 1500, 22000, 1])
def test_create_shipment_with_weight(service, make_shipment, repository, weight):
    shipment_99 = make_shipment("SHP099", "CUST099", origin="New York", destination="Florida", weight=weight)
    output = service.create_shipments(shipment_99)
    assert isinstance(output, Shipment)
    assert output.weight == weight
    assert output.status == "Ordered"
    assert repository.exists(shipment_99.load_id)
    
@pytest.mark.parametrize(
    "current_status, new_status",
    [
        ("Ordered", "Tendered"),
        ("Tendered", "Booked"),
        ("Booked", "Loading"),
        ("Loading", "Picked Up"),
        ("Picked Up", "Unloading"),
        ("Unloading", "Delivered")
    ]
)
def test_valid_status_transitions(service, repository, make_shipment, current_status, new_status):
    shipment_100 = make_shipment("SHP100", "CUST100", origin="Nice", destination="Paris", weight=900)
    test_load_100 = service.create_shipments(shipment_100)
    test_load_100.status = current_status
    repository.update(test_load_100)
    update = service.update_shipment(shipment_100.load_id, new_status)
    assert isinstance(update, Shipment)
    assert update.load_id == shipment_100.load_id
    assert update.status == new_status
    load_100 = service.get_shipment(test_load_100.load_id)
    assert load_100.status == new_status

@pytest.mark.parametrize("current_status, new_status", 
    [
        ("Ordered", "Booked"),
        ("Tendered", "Delivered"),
        ("Booked", "Ordered"),
        ("Loading", "Tendered"),
        ("Picked Up", "Booked"),
        ("Unloading", "Loading"),
        ("Cancelled", "Booked"),
        ("Delivered", "Ordered")
    ]
)
def test_invalid_status_transitions(service, make_shipment, repository, current_status, new_status):
    shipment111 = make_shipment("SHP111", "CUST111", origin="Paris", destination="Milan")
    load111 = service.create_shipments(shipment111)
    load111.status = current_status
    repository.update(load111)
    with pytest.raises(InvalidStatusTransitionError):
        service.update_shipment(load111.load_id, new_status)
    output = service.get_shipment(load111.load_id)
    assert output.status == current_status
    assert len(repository.get_all()) == 1
    
@pytest.mark.parametrize("current_status", ["Ordered", "Tendered", "Booked"])
def test_valid_cancellations(service, make_shipment, repository, current_status):
    shipment222 = make_shipment("SHP222", "CUST222", origin="Paris", destination="Amsterdam")
    load222 = service.create_shipments(shipment222)
    load222.status = current_status
    cancel222 = service.cancel_shipment(load222.load_id, "internal")
    assert isinstance(cancel222, Shipment)
    retrieve222 = service.get_shipment(load222.load_id)
    assert cancel222.load_id == retrieve222.load_id
    assert cancel222.status == "Cancelled"
    assert retrieve222.status == "Cancelled"
    assert len(repository.get_all()) == 1
    
@pytest.mark.parametrize("current_status", ["Loading", "Picked Up", "Unloading", "Cancelled", "Delivered"])
def test_invalid_cancellations(service, make_shipment, repository, current_status):
    shipment151 = make_shipment("SHP151", "CUST151", origin="New Jersey", destination="Bogota", weight=1200)
    load151 = service.create_shipments(shipment151)
    load151.status = current_status
    repository.update(load151)
    with pytest.raises(InvalidStatusTransitionError):
        service.cancel_shipment(load151.load_id, "internal")
    retrieve_output = service.get_shipment(load151.load_id)
    assert repository.exists(retrieve_output.load_id)
    assert retrieve_output.status == current_status
    assert len(repository.get_all()) == 1

# @pytest.mark.parametrize()
def test_complete_shipment_lifecycle(service, repository, make_shipment):
    shipment911 = make_shipment("SHP911", "CUST911", origin="London", destination="Leicester", weight=120)
    load911 = service.create_shipments(shipment911)
    permited_statuses = ["Tendered", "Booked", "Loading", "Picked Up", "Unloading", "Delivered"]
    
    for update in permited_statuses:
        stat_update = service.update_shipment(load911.load_id, update)
        assert stat_update.status == update
    output = service.get_shipment(load911.load_id)
    assert output.status == "Delivered"
    assert len(repository.get_all()) == 1

@pytest.mark.parametrize("current_status", ["Ordered", "Tendered", "Booked"])   
def test_cancellation_through_update(service, make_shipment, repository, current_status):
    shipment777 = make_shipment("SHP777", "CUST777")
    load777 = service.create_shipments(shipment777)
    load777.status = current_status
    repository.update(load777)
    with pytest.raises(UnauthorizedCancellationError):
        service.update_shipment(load777.load_id, "Cancelled")
    output = service.get_shipment(load777.load_id)
    assert output.status == current_status
    assert len(repository.get_all()) == 1
    
def test_empty_shipment_storage(service):
    output = service.get_all_shipments()
    assert type(output) is list
    assert output == []

def test_no_shipments_matching_status(service, repository, make_shipment):
    shipment877 = make_shipment("SHP877", "CUST877")
    service.create_shipments(shipment877)
    output = service.get_shipment_by_status("Delivered")
    assert output == []
    assert len(repository.get_all()) == 1

def test_no_shipments_matching_customer(service, repository, make_shipment):
    shipment001 = make_shipment("SHP001", "CUST001")
    service.create_shipments(shipment001)
    output = service.get_shipments_by_customer("CUST999")
    assert output == []
    assert len(repository.get_all()) == 1
    
def test_cancellation_with_invalid_current_status(service, repository, make_shipment):
    shipment_final = make_shipment("SHP112", "CUST112")
    load_final = service.create_shipments(shipment_final)
    load_final.status = "Unknown"
    repository.update(load_final)
    with pytest.raises(InvalidStatusError):
        service.cancel_shipment(load_final.load_id, "internal")
    output = service.get_shipment(load_final.load_id)
    assert output.status == "Unknown"
    assert len(repository.get_all()) == 1
         