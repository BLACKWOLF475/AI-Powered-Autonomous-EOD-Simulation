from openenv.core.env_server import create_fastapi_app
from .environment import EODEnvironment
from models import EODAction, EODObservation

app = create_fastapi_app(
    EODEnvironment,
    action_cls=EODAction,
    observation_cls=EODObservation
)