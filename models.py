from openenv.core.env_server import Action, Observation, State
from typing import List

# -------- ACTION --------
class EODAction(Action):
    action_type: str


# -------- OBSERVATION --------
class EODObservation(Observation):
    phase: str
    position: int
    bomb_position: int
    signal_strength: str
    wires: List[str]
    message: str


# -------- STATE --------
class EODState(State):
    phase: str = "search"
    bomb_position: int = 0
    step_count: int = 0