class ShipmentNotFoundError(Exception):
    pass
class DuplicateShipmentError(Exception):
    pass
class InvalidInitialStatusError(Exception):
    pass
class InvalidStatusTransitionError(Exception):
    pass
class InvalidStatusError(Exception):
    pass
class UnauthorizedCancellationError(Exception):
    pass