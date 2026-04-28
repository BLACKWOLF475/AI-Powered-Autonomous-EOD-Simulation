import random
import uuid
from openenv.core.env_server import Environment
from models import EODAction, EODObservation, EODState

class EODEnvironment(Environment):
    SUPPORTS_CONCURRENT_SESSIONS = True
    GRID_SIZE = 7

    def __init__(self):
        self._state = EODState()
        self.agent_pos = 0
        self.bomb_pos = 0
        self.phase = "search"
        self.correct_wire = "red"
        self.wires = ["red", "blue", "green"]

    def reset(self, seed=None, episode_id=None, **kwargs):
        self.agent_pos = random.randint(0, 6)
        self.bomb_pos = random.randint(0, 6)
        self.phase = "search"

        self._state = EODState(
            episode_id=episode_id or str(uuid.uuid4()),
            step_count=0,
            phase=self.phase,
            bomb_position=self.bomb_pos,
        )

        return self._obs(False, 0.0, "Start searching")

    def step(self, action: EODAction, **kwargs):
        self._state.step_count += 1

        # ---------- SEARCH ----------
        if self.phase == "search":
            old_dist = abs(self.agent_pos - self.bomb_pos)

            if action.action_type == "move_left":
                self.agent_pos = max(0, self.agent_pos - 1)

            elif action.action_type == "move_right":
                self.agent_pos = min(6, self.agent_pos + 1)

            elif action.action_type == "scan":
                if self.agent_pos == self.bomb_pos:
                    self.phase = "analyze"
                    return self._obs(False, 0.8, "Bomb detected!")

            new_dist = abs(self.agent_pos - self.bomb_pos)

            reward = 0.2 if new_dist < old_dist else -0.2
            return self._obs(False, reward, "Searching...")

        # ---------- ANALYZE ----------
        if self.phase == "analyze":
            if action.action_type == "confirm_target":
                self.phase = "defuse"
                return self._obs(False, 0.5, "Target confirmed")

            return self._obs(False, -0.2, "Analyzing...")

        # ---------- DEFUSE ----------
        if self.phase == "defuse":
            if action.action_type == "cut_red":
                return self._obs(True, 1.0, "Defused successfully!")

            return self._obs(True, -1.0, "Explosion!")

    @property
    def state(self):
        return self._state

    def _obs(self, done, reward, msg):
        dist = abs(self.agent_pos - self.bomb_pos)

        # 🔥 NOISE added
        noise = random.choice([-1, 0, 1])
        noisy_dist = max(0, dist + noise)

        if noisy_dist == 0:
            signal = "high"
        elif noisy_dist <= 2:
            signal = "medium"
        else:
            signal = "low"

        return EODObservation(
            done=done,
            reward=reward,
            phase=self.phase,
            position=self.agent_pos,
            bomb_position=self.bomb_pos if self.phase != "search" else -1,
            signal_strength=signal,
            wires=self.wires,
            message=msg,
        )