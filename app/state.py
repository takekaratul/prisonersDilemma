from __future__ import annotations
import random
import string
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
import hashlib

AVATARS = [
    "img/avatars/fruit-apple.svg",
    "img/avatars/fruit-banana.svg",
    "img/avatars/fruit-cherry.svg",
    "img/avatars/fruit-grape.svg",
    "img/avatars/fruit-orange.svg",
    "img/avatars/fruit-lemon.svg",
    "img/avatars/fruit-watermelon.svg",
    "img/avatars/fruit-strawberry.svg",
    "img/avatars/fruit-pineapple.svg",
    "img/avatars/fruit-peach.svg",
    "img/avatars/fruit-pear.svg",
    "img/avatars/fruit-kiwi.svg",
    "img/avatars/fruit-mango.svg",
    "img/avatars/fruit-blueberry.svg",
    "img/avatars/fruit-plum.svg",
    "img/avatars/fruit-coconut.svg",
    "img/avatars/fruit-pomegranate.svg",
    "img/avatars/fruit-lime.svg",
    "img/avatars/fruit-apricot.svg",
    "img/avatars/fruit-dragonfruit.svg",
    "img/avatars/fruit-raspberry.svg",
    "img/avatars/fruit-blackberry.svg",
    "img/avatars/fruit-papaya.svg",
    "img/avatars/fruit-grapefruit.svg",
    "img/avatars/fruit-fig.svg",
]


def generate_code(length: int = 6) -> str:
    return ''.join(random.choice(string.ascii_uppercase + string.digits) for _ in range(length))

def hash_password(pw: Optional[str]) -> Optional[str]:
    if not pw:
        return None
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()


@dataclass
class Player:
    id: str
    name: str
    score: int = 0
    is_host: bool = False
    connected: bool = True
    avatar: str = AVATARS[0]
    password_hash: Optional[str] = None


@dataclass
class Round:
    player_a: str
    player_b: str
    choice_a: Optional[str] = None  # 'C' or 'D'
    choice_b: Optional[str] = None
    resolved: bool = False

    def submit_choice(self, player_id: str, choice: str) -> None:
        if player_id == self.player_a:
            self.choice_a = choice
        elif player_id == self.player_b:
            self.choice_b = choice
        self.resolved = self.choice_a is not None and self.choice_b is not None

    def outcome(self) -> Optional[Dict[str, int]]:
        if not self.resolved:
            return None
        a = self.choice_a
        b = self.choice_b
        # Payoff matrix: CC=(3,3), CD=(0,5), DC=(5,0), DD=(1,1)
        if a == 'C' and b == 'C':
            return {self.player_a: 3, self.player_b: 3}
        if a == 'C' and b == 'D':
            return {self.player_a: 0, self.player_b: 5}
        if a == 'D' and b == 'C':
            return {self.player_a: 5, self.player_b: 0}
        return {self.player_a: 1, self.player_b: 1}


@dataclass
class Room:
    code: str
    host_id: str
    players: Dict[str, Player] = field(default_factory=dict)
    connections: Set[str] = field(default_factory=set)  # player_ids currently connected
    current_round: Optional[Round] = None
    history: List[Round] = field(default_factory=list)
    rounds_min: int = 0
    rounds_max: int = 0
    rounds_target_per_player: Optional[int] = None
    rounds_played: Dict[str, int] = field(default_factory=dict)
    finished: bool = False

    def add_player(self, player: Player) -> None:
        self.players[player.id] = player
        self.connections.add(player.id)
        # Initialize rounds played tracking
        self.rounds_played.setdefault(player.id, 0)

    def remove_player(self, player_id: str) -> None:
        if player_id in self.connections:
            self.connections.remove(player_id)
        if player_id in self.players:
            self.players[player_id].connected = False

    def get_player_by_name(self, name: str) -> Optional[Player]:
        for p in self.players.values():
            if p.name.lower() == name.lower():
                return p
        return None

    def select_two_players(self) -> Optional[Round]:
        # If target rounds are set, only allow players who haven't reached it
        if self.rounds_target_per_player is not None:
            eligible = [p.id for p in self.players.values() if p.connected and self.rounds_played.get(p.id, 0) < self.rounds_target_per_player]
        else:
            eligible = [p.id for p in self.players.values() if p.connected]
        if len(eligible) < 2:
            return None
        pair = random.sample(eligible, 2)
        self.current_round = Round(player_a=pair[0], player_b=pair[1])
        return self.current_round

    def apply_outcome(self) -> Optional[Dict[str, int]]:
        if not self.current_round or not self.current_round.resolved:
            return None
        delta = self.current_round.outcome()
        if not delta:
            return None
        for pid, points in delta.items():
            if pid in self.players:
                self.players[pid].score += points
        # Increment rounds played for both participants if target tracking is enabled
        a = self.current_round.player_a
        b = self.current_round.player_b
        self.rounds_played[a] = self.rounds_played.get(a, 0) + 1
        self.rounds_played[b] = self.rounds_played.get(b, 0) + 1
        # Track resolved round in history
        self.history.append(self.current_round)
        # Check if tournament finished
        if self.rounds_target_per_player is not None:
            all_done = all(self.rounds_played.get(p.id, 0) >= self.rounds_target_per_player for p in self.players.values())
            if all_done:
                self.finished = True
        return delta

    def last_choices(self, player_id: str, n: int = 5) -> List[str]:
        choices: List[str] = []
        for rnd in reversed(self.history):
            if rnd.player_a == player_id and rnd.choice_a:
                choices.append(rnd.choice_a)
            elif rnd.player_b == player_id and rnd.choice_b:
                choices.append(rnd.choice_b)
            if len(choices) >= n:
                break
        return choices

    def set_round_bounds(self, rounds_min: int, rounds_max: int) -> None:
        if rounds_min <= 0 or rounds_max <= 0 or rounds_min > rounds_max:
            raise ValueError("Invalid round bounds")
        self.rounds_min = rounds_min
        self.rounds_max = rounds_max
        self.rounds_target_per_player = random.randint(rounds_min, rounds_max)
        # Reset tracking
        self.finished = False
        self.rounds_played = {pid: 0 for pid in self.players.keys()}
        # Clear any current round selection
        self.current_round = None

    def winners(self) -> List[Player]:
        if not self.players:
            return []
        # Find max score and return players with that score
        max_score = max(p.score for p in self.players.values())
        return [p for p in self.players.values() if p.score == max_score]


class GameState:
    def __init__(self) -> None:
        self.rooms: Dict[str, Room] = {}

    def create_room(self, host_name: str, host_id: Optional[str] = None, avatar: Optional[str] = None, password: Optional[str] = None) -> Room:
        code = generate_code()
        while code in self.rooms:
            code = generate_code()
        pid = host_id or generate_code(8)
        host = Player(
            id=pid,
            name=host_name,
            is_host=True,
            avatar=avatar or random.choice(AVATARS),
            password_hash=hash_password(password),
        )
        room = Room(code=code, host_id=pid)
        room.add_player(host)
        self.rooms[code] = room
        return room

    def get_room(self, code: str) -> Optional[Room]:
        return self.rooms.get(code)

    def join_room(self, code: str, name: str, player_id: Optional[str] = None, avatar: Optional[str] = None, password: Optional[str] = None) -> Optional[Player]:
        room = self.get_room(code)
        if not room:
            return None
        existing = room.get_player_by_name(name)
        if existing:
            # If a password is set, require match; otherwise, set it on first login
            if existing.password_hash:
                if hash_password(password) != existing.password_hash:
                    return None
            else:
                existing.password_hash = hash_password(password)
            existing.connected = True
            room.connections.add(existing.id)
            return existing
        # Create new player
        pid = player_id or generate_code(8)
        player = Player(
            id=pid,
            name=name,
            avatar=avatar or random.choice(AVATARS),
            password_hash=hash_password(password),
        )
        room.add_player(player)
        return player

    def submit_choice(self, code: str, player_id: str, choice: str) -> Optional[Dict[str, int]]:
        room = self.get_room(code)
        if not room or not room.current_round:
            return None
        room.current_round.submit_choice(player_id, choice)
        if room.current_round.resolved:
            return room.apply_outcome()
        return None


# Global game state for simplicity
GAME = GameState()
