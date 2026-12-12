from pathlib import Path
from logging_config import configure_logging
from service import ShipmentService
from model import Shipment
from exceptions import ShipmentNotFoundError, InvalidInitialStatusError, InvalidStatusError 
from exceptions import InvalidStatusTransitionError, UnauthorizedCancellationError, DuplicateShipmentError
from repository import ShipmentRepository
if __name__ == "__main__":
    log_file = Path.cwd()/"shipment.log"
    configure_logging(log_file)
    repository = ShipmentRepository()
    service = ShipmentService(repository)
    shipment1 = Shipment(
        load_id="SHP001",
        customer_id="CUST001",
        origin="Amsterdam",
        destination="Genk",
        weight=100
    )
    shipment2 = Shipment(
        load_id="SHP002",
        customer_id="CUST002",
        origin="Barcelona",
        destination="Wroclaw",
        weight=100
    )

    shipment3 = Shipment(
        load_id="SHP003",
        customer_id="CUST002",
        origin="Warsaw",
        destination="Wroclaw",
        weight=500,
    )
    try:
        test_load = service.create_shipments(shipment1)
        duplicate_load = service.create_shipments(shipment3)
        # booked_load = service.update_shipment("SHP001", "Tendered")
        # booked_load = service.update_shipment("SHP001", "Booked")
        # booked_load = service.update_shipment("SHP001", "Loading")
        # shipment1.status = "Delivered"
        shipment1.weight = 3000
        print(shipment1)
        print("Original shipment:")
        print(shipment1)
        print(shipment1 is repository.get("SHP001"))
        print("Stored shipment:")
        print(repository.get("SHP001"))
        # booked_load = service.update_shipment("SHP001", "Picked Up")
        # booked_load = service.update_shipment("SHP001", "Unloading")
        # booked_load = service.update_shipment("SHP001", "Delivered")
        # invalid_load = service.get_shipment("SHP007")
        # update_invalid = service.update_shipment("SHP001", "Delivered")
        # invalid_status = service.get_shipment_by_status("Sealed")
        cancel_load = service.cancel_shipment("SHP001", "internal")
        print(cancel_load)
        # cancel_invalid = service.update_shipment("SHP011", "Cancelled")
    except ShipmentNotFoundError as error:
        print(error)
    except DuplicateShipmentError as error:
        print(error)
    except InvalidStatusTransitionError as error:
        print(error)
    except InvalidStatusError as error:
        print(error)
    except UnauthorizedCancellationError as error:
        print(error)
    except InvalidInitialStatusError as error:
        print(error)