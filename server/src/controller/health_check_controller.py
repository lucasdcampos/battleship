import logging

from fastapi import APIRouter, status

from src.model.dto.health_check_response import HealthCheckResponse


logger = logging.getLogger(__name__)
health_check_controller = APIRouter()
@health_check_controller.get(
    "/health/",
    tags=["Health Check"],
    summary="Perform a Health Check",
    response_description="Return HTTP Status Code 200 (OK)",
    status_code=status.HTTP_200_OK,
    response_model=HealthCheckResponse,
)
def get_health() -> HealthCheckResponse:
    """
    ## Perform a Health Check
    Endpoint to perform a healthcheck on. This endpoint can primarily be used Docker
    to ensure a robust container orchestration and management is in place. Other
    services which rely on proper functioning of the API service will not deploy if this
    endpoint returns any other HTTP status code except 200 (OK).
    Returns:
        HealthCheck: Returns a JSON response with the health status
    """
    logger.info("Querying for Health Check Endpoint")
    return HealthCheckResponse(status="OK")
