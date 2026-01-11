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

PRISONER_DILEMMA_SCENARIOS = [
    "The Last Slice of Pizza: Share it or grab it?",
    "The Bathroom Break: Leave the meeting together or one stays?",
    "The Dating App Match: Both matched with the same person. Back off or pursue?",
    "The Group Project: Both work hard or one freeloads?",
    "The Parking Spot: Two drivers, one spot. Yield or race?",
    "The Wi-Fi Password: Share passwords or keep them secret?",
    "The Elevator Button: Both want floor 3. Who presses it?",
    "The Gym Equipment: Last machine available. Share time or claim it?",
    "The Birthday Gift: Both forgot. Chip in together or one pays?",
    "The TV Remote: Want different shows. Take turns or grab it?",
    "The Coffee Run: Both need coffee. One goes or both go?",
    "The Restaurant Bill: Split evenly or itemize?",
    "The Uber Ride: Both going same way. Share or separate rides?",
    "The Netflix Password: Share account or keep separate?",
    "The Office Snacks: Last donut. Share or grab it?",
    "The Concert Tickets: Only one pair left. One buys or both try?",
    "The Queue Jump: Both in hurry. Wait in line or cut?",
    "The Movie Choice: Different preferences. Compromise or insist?",
    "The Room Temperature: One hot, one cold. Find middle or one wins?",
    "The Last Beer: Share it or chug it?",
    "The Homework Copy: Share answers or work independently?",
    "The Group Chat: Both saw message. Who responds first?",
    "The Dishwashing: Both finished eating. Wash together or one does it?",
    "The Vacation Planning: Different destinations. Compromise or vote?",
    "The Gift Exchange: Both forgot to buy. Share one gift or none?",
    "The Conference Call: Both muted. Who unmutes first?",
    "The Seat Selection: Both want window. Share or one gets it?",
    "The Last Cookie: Split it or one takes it?",
    "The Meeting Prep: Both need to prepare. Help each other or solo?",
    "The Parking Meter: One has change. Share or one pays?",
    "The Phone Charger: Only one port. Share time or one uses it?",
    "The Playlist Control: Different music taste. Take turns or battle?",
    "The Grocery Shopping: Both need items. Go together or separately?",
    "The Carpool: Both going to work. Drive together or separately?",
    "The Restaurant Table: Last table for two. Share or one takes it?",
    "The Movie Spoiler: One saw it, one didn't. Stay quiet or spoil?",
    "The Office Chair: Both want the comfy one. Rotate or claim?",
    "The Last Napkin: Share it or one uses it?",
    "The Board Game: Both want to go first. Roll dice or flip coin?",
    "The Zoom Background: Both need to change. Help each other or solo?",
    "The Gym Shower: Last available. Wait or rush?",
    "The Birthday Cake: Last slice. Share or claim it?",
    "The Library Book: Both need the same book. Share or first wins?",
    "The Parking Validation: One has ticket. Share or one validates?",
    "The Hotel Room: One bed. Share or one sleeps on floor?",
    "The Last Umbrella: Share it or one takes it?",
    "The Office Printer: Both need to print. Take turns or queue?",
    "The Elevator Wait: Both waiting. Enter together or one goes first?",
    "The Restaurant Reservation: Last table. Share or one books it?",
    "The Movie Tickets: Limited seats. Buy together or separately?",
    "The Concert Merch: Last shirt in your size. Share or one buys?",
    "The Coffee Shop: Last table. Share or one takes it?",
    "The Office Meeting: Both need to present. Go together or one goes?",
    "The Group Photo: Both want to be in front. Compromise or push?",
    "The Last Bite: Share dessert or one finishes it?",
    "The Parking Space: Tight spot. Help park or let them struggle?",
    "The Office Birthday: Both forgot card. Sign together or one signs?",
    "The Movie Snacks: One bag of popcorn. Share or one eats?",
    "The Conference Room: Both need it. Share time or one books it?",
    "The Last Chocolate: Split it or one takes it?",
    "The Office Supplies: Last pen. Share or one keeps it?",
    "The Restaurant Special: Last one available. Share or one orders?",
    "The Movie Marathon: Different movies. Watch together or separately?",
    "The Office Party: Both need to bring food. Coordinate or bring same?",
    "The Last Seat: On the bus. Stand together or one sits?",
    "The Group Project Deadline: Both procrastinated. Help each other or solo?",
    "The Office Microwave: Both need it. Wait or rush?",
    "The Restaurant Booth: Both prefer booths. Share or one gets it?",
    "The Movie Theater: Both want center seats. Compromise or one wins?",
    "The Office Happy Hour: Both want to go. Go together or separately?",
    "The Last Drink: At the bar. Share or one finishes?",
    "The Group Chat Reply: Both read message. Who responds?",
    "The Office Parking: Both arrived late. Share spot or first wins?",
    "The Restaurant Check: Both want to pay. Split or one pays?",
    "The Movie Choice: Different genres. Compromise or flip coin?",
    "The Office Desk: Both want window view. Rotate or one claims?",
    "The Last Muffin: At breakfast. Share or one takes it?",
    "The Group Presentation: Both need to speak. Share time or one dominates?",
    "The Office Coffee: Last cup. Share or one drinks?",
    "The Restaurant Wait: Long line. Wait together or one leaves?",
    "The Movie Snacks: One large popcorn. Share or one eats?",
    "The Office Meeting: Both need to contribute. Take turns or both speak?",
    "The Last Sandwich: At lunch. Split or one takes it?",
    "The Group Activity: Both want to participate. Share or one goes?",
    "The Office Break: Both need break. Go together or separately?",
    "The Restaurant Dessert: Last piece of cake. Share or one orders?",
    "The Movie Time: Different showtimes. Go together or separately?",
    "The Office Chair: Both want ergonomic one. Rotate or one keeps?",
    "The Last Cookie: In the jar. Share or one takes it?",
    "The Group Decision: Different opinions. Compromise or vote?",
    "The Office Snacks: Last granola bar. Share or one takes it?",
    "The Restaurant Table: Both prefer corner. Share or one gets it?",
    "The Movie Genre: Different preferences. Take turns choosing?",
    "The Office Project: Both assigned to it. Work together or divide?",
    "The Last Drink: At the water cooler. Share or one finishes?",
    "The Group Event: Both want to attend. Go together or separately?",
    "The Office Supplies: Last stapler. Share or one keeps it?",
    "The Restaurant Appetizer: Both want same one. Order two or share?",
    "The Movie Seats: Both want aisle. Compromise or one gets it?",
    "The Office Task: Both need to complete it. Help each other or solo?",
    "The Last Bite: Of the cake. Share or one finishes it?",
    "The Group Vote: Different choices. Discuss or just vote?",
    "The Office Space: Both want bigger desk. Share space or one gets it?",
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
    scenario: str = ""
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
        # Find players with the lowest number of rounds played
        min_rounds = min(self.rounds_played.get(pid, 0) for pid in eligible)
        least_played = [pid for pid in eligible if self.rounds_played.get(pid, 0) == min_rounds]
        
        if len(least_played) >= 2:
            # If we have at least 2 players with the minimum rounds, randomly pick 2 from them
            pair = random.sample(least_played, 2)
        else:
            # If only one player has minimum rounds, pick that player
            # and pick the other from players with second least rounds
            player_a = least_played[0]
            # Find second minimum rounds (exclude players with minimum rounds)
            remaining = [pid for pid in eligible if pid != player_a]
            if not remaining:
                return None
            second_min_rounds = min(self.rounds_played.get(pid, 0) for pid in remaining)
            second_least_played = [pid for pid in remaining if self.rounds_played.get(pid, 0) == second_min_rounds]
            player_b = random.choice(second_least_played)
            pair = [player_a, player_b]
        scenario = random.choice(PRISONER_DILEMMA_SCENARIOS)
        self.current_round = Round(player_a=pair[0], player_b=pair[1], scenario=scenario)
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
