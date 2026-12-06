from model import Shipment
from exceptions import (
    ShipmentNotFoundError,
    InvalidInitialStatusError,
    InvalidStatusError,
    InvalidStatusTransitionError,
    UnauthorizedCancellationError,
    DuplicateShipmentError,
)
from repository import ShipmentRepository
import logging

logger = logging.getLogger(__name__)

class ShipmentService:
    def __init__(self, repository: ShipmentRepository):
        # self.loads_db = {} # Remove
        self.status_updates = {
            "Ordered": ["Tendered", "Cancelled"],
            "Tendered": ["Booked", "Cancelled"],
            "Booked": ["Loading", "Cancelled"],
            "Loading": ["Picked Up"],
            "Picked Up": ["Unloading"],
            "Unloading": ["Delivered"],
            "Delivered": [],
            "Cancelled": [],
        }
        self.repository = repository

    def create_shipments(self, loads: Shipment) -> Shipment:
        logger.debug(
            "Initiating load %s for customer %s", loads.load_id, loads.customer_id
        )
        if loads.status != "Ordered":
            logger.warning(
                "%s status not permitted for load %s during order creation",
                loads.status,
                loads.load_id,
            )
            raise InvalidInitialStatusError(
                f"{loads.status} status not permitted during order creation"
            )
        if self.repository.exists(loads.load_id):
            logger.warning("%s already exists", loads.load_id)
            raise DuplicateShipmentError(f"{loads.load_id} already exist")
        self.repository.add(loads)
        logger.info(
            "Load %s successfully created for customer %s",
            loads.load_id,
            loads.customer_id,
        )
        return loads

    def get_shipment(self, load_id: str) -> Shipment:
        logger.debug("Retrieving %s", load_id)
        if not load_id in self.loads_db.keys():
            logger.warning("Load %s does not exist", load_id)
            raise ShipmentNotFoundError(f"Load {load_id} does not exist")
        load = self.loads_db[load_id]
        return load

    def update_shipment(self, load_id: str, new_status: str) -> Shipment:
        logger.debug("Updating %s with requested status of %s", load_id, new_status)
        if new_status == "Cancelled":
            logger.warning(
                "%s status for load %s requires elevated permission",
                new_status,
                load_id,
            )
            raise UnauthorizedCancellationError(
                f"Load cancellation requires user permission"
            )
        loads = self.get_shipment(load_id)
        permitted_status = self.status_updates[loads.status]
        if new_status not in permitted_status:
            logger.warning(
                "%s status update not permitted for load %s", new_status, load_id
            )
            raise InvalidStatusTransitionError(
                f"{new_status} status update not allowed"
            )
        previous_status = loads.status
        loads.status = new_status
        logger.info(
            "Load %s successfully updated from %s to %s ",
            load_id,
            previous_status,
            new_status,
        )
        return loads

    def get_all_shipments(self) -> list[Shipment]:
        logger.debug("Retrieving all shipments")
        loads = self.loads_db.values()
        logger.debug("Number of shipments retrieved: %s", len(loads))
        return list(loads)

    def get_shipment_by_status(self, status: str) -> list[Shipment]:
        if status not in self.status_updates:
            logger.warning("Status %s does not exist", status)
            raise InvalidStatusError("Load status does not exist")
        loads = self.get_all_shipments()
        output_loads = [load for load in loads if load.status == status]
        logger.debug("Retrieving %s shipments by status: %s", len(output_loads), status)
        return output_loads

    def get_shipments_by_customer(self, customer: str) -> list[Shipment]:
        loads = self.get_all_shipments()
        customer_loads = [load for load in loads if load.customer_id == customer]
        logger.debug("Retrieving %s shipment(s) for %s", len(customer_loads), customer)
        return customer_loads

    def cancel_shipment(self, load_id: str, user: str) -> Shipment:
        logger.debug("%s cancellation initiated by user: %s", load_id, user)
        if user != "internal":
            logger.warning(
                "Unauthorized user %s attempting to cancel load %s", user, load_id
            )
            raise UnauthorizedCancellationError("Access restricted, user not allowed")
        load = self.get_shipment(load_id)
        if load.status not in self.status_updates:
            logger.warning("%s status does not exist for load %s", load.status, load_id)
            raise InvalidStatusError(f"{load.status} status does not exist")
        permitted_status = self.status_updates[load.status]
        if "Cancelled" not in permitted_status:
            logger.warning(
                "Cannot cancel load %s with current status %s", load_id, load.status
            )
            raise InvalidStatusTransitionError("Cancellation not permitted")
        previous_status = load.status
        load.status = "Cancelled"
        logger.info(
            "Load %s successfully updated from %s to %s",
            load_id,
            previous_status,
            load.status,
        )
        return load
if __name__ == "__main__":
    service = ShipmentService()
    print(service)