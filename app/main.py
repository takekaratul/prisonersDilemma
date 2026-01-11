from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Dict, Set

from .state import GAME, Room, AVATARS

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Track WebSocket connections per room code
room_sockets: Dict[str, Set[WebSocket]] = {}


def get_room_sockets(code: str) -> Set[WebSocket]:
    return room_sockets.setdefault(code, set())


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    error = request.query_params.get("error")
    code_prefill = request.query_params.get("code") or ""
    name_prefill = request.query_params.get("name") or ""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "avatars": AVATARS,
        "error": error,
        "code_prefill": code_prefill,
        "name_prefill": name_prefill,
    })


@app.post("/create-room")
async def create_room(name: str = Form(...), avatar: str = Form(None), password: str = Form(None), rounds_min: int = Form(None), rounds_max: int = Form(None)):
    room = GAME.create_room(host_name=name, avatar=avatar, password=password)
    # Initialize round bounds if provided
    if rounds_min and rounds_max:
        try:
            room.set_round_bounds(int(rounds_min), int(rounds_max))
        except Exception:
            pass
    return RedirectResponse(url=f"/room/{room.code}?pid={room.host_id}", status_code=303)


@app.post("/join-room")
async def join_room(code: str = Form(...), name: str = Form(...), avatar: str = Form(None), password: str = Form(None)):
    player = GAME.join_room(code=code.upper(), name=name, avatar=avatar, password=password)
    if not player:
        room = GAME.get_room(code.upper())
        err = "JOIN_FAILED"
        if not room:
            err = "NO_ROOM"
        else:
            existing = room.get_player_by_name(name)
            if existing and existing.password_hash:
                err = "BAD_PASSWORD"
        return RedirectResponse(url=f"/?error={err}&code={code.upper()}&name={name}", status_code=303)
    return RedirectResponse(url=f"/room/{code.upper()}?pid={player.id}", status_code=303)


@app.get("/room/{code}", response_class=HTMLResponse)
async def room_page(request: Request, code: str, pid: str):
    room = GAME.get_room(code.upper())
    if not room:
        return templates.TemplateResponse("not_found.html", {"request": request, "code": code})
    is_host = pid == room.host_id
    player = room.players.get(pid)
    return templates.TemplateResponse("room.html", {
        "request": request,
        "room": room,
        "player": player,
        "is_host": is_host,
        "player_names": {p.id: p.name for p in room.players.values()}
    })


@app.post("/room/{code}/start-round")
async def start_round(code: str, pid: str = Form(...)):
    room = GAME.get_room(code.upper())
    if not room or pid != room.host_id:
        return RedirectResponse(url=f"/room/{code.upper()}?pid={pid}", status_code=303)
    # If tournament finished, do not start more rounds
    if room.finished:
        return RedirectResponse(url=f"/room/{code.upper()}?pid={pid}", status_code=303)
    rnd = room.select_two_players()
    # notify via websockets
    payload = {
        "type": "round_start",
        "players": [rnd.player_a, rnd.player_b] if rnd else [],
        "scenario": rnd.scenario if rnd else None
    }
    for ws in list(get_room_sockets(code.upper())):
        try:
            await ws.send_json(payload)
        except Exception:
            pass
    return RedirectResponse(url=f"/room/{code.upper()}?pid={pid}", status_code=303)


@app.post("/room/{code}/set-rounds")
async def set_rounds(code: str, pid: str = Form(...), rounds_min: int = Form(...), rounds_max: int = Form(...)):
    room = GAME.get_room(code.upper())
    if not room or pid != room.host_id:
        return RedirectResponse(url=f"/room/{code.upper()}?pid={pid}", status_code=303)
    try:
        room.set_round_bounds(rounds_min, rounds_max)
    except Exception:
        # On invalid input, ignore and redirect back
        return RedirectResponse(url=f"/room/{code.upper()}?pid={pid}", status_code=303)
    # Broadcast updated state to all
    payload = {
        "type": "state",
        "room": {
            "players": {p.id: {"name": p.name, "score": p.score, "avatar": p.avatar} for p in room.players.values()},
            "current_round": None,
            "delta": None,
            "history": None,
            "rounds": {
                "min": room.rounds_min,
                "max": room.rounds_max,
                "target": room.rounds_target_per_player,
                "played": room.rounds_played,
            },
            "finished": room.finished,
            "winners": []
        }
    }
    for ws in list(get_room_sockets(code.upper())):
        try:
            await ws.send_json(payload)
        except Exception:
            pass
    return RedirectResponse(url=f"/room/{code.upper()}?pid={pid}", status_code=303)


@app.post("/room/{code}/choice")
async def submit_choice(code: str, pid: str = Form(...), choice: str = Form(...)):
    delta = GAME.submit_choice(code.upper(), pid, choice)
    room = GAME.get_room(code.upper())
    # broadcast state update
    payload = {
        "type": "state",
        "room": {
            "players": {p.id: {"name": p.name, "score": p.score, "avatar": p.avatar} for p in room.players.values()},
            "current_round": None if not room.current_round else {
                "a": room.current_round.player_a,
                "b": room.current_round.player_b,
                "scenario": room.current_round.scenario,
                "choice_a": room.current_round.choice_a,
                "choice_b": room.current_round.choice_b,
                "resolved": room.current_round.resolved,
            },
            "delta": delta,
            "history": None if not room.current_round else {
                "a": room.last_choices(room.current_round.player_a, 5),
                "b": room.last_choices(room.current_round.player_b, 5),
            },
            "rounds": {
                "min": room.rounds_min,
                "max": room.rounds_max,
                "target": room.rounds_target_per_player,
                "played": room.rounds_played,
            },
            "finished": room.finished,
            "winners": [
                {"id": p.id, "name": p.name, "score": p.score} for p in room.winners()
            ] if room.finished else []
        }
    }
    for ws in list(get_room_sockets(code.upper())):
        try:
            await ws.send_json(payload)
        except Exception:
            pass
    return RedirectResponse(url=f"/room/{code.upper()}?pid={pid}", status_code=303)


@app.websocket("/ws/{code}")
async def websocket_room(ws: WebSocket, code: str):
    await ws.accept()
    sockets = get_room_sockets(code.upper())
    sockets.add(ws)
    try:
        # On connect, push current state
        room = GAME.get_room(code.upper())
        await ws.send_json({
            "type": "state",
            "room": None if not room else {
                "players": {p.id: {"name": p.name, "score": p.score, "avatar": p.avatar} for p in room.players.values()},
                "current_round": None if not room.current_round else {
                    "a": room.current_round.player_a,
                    "b": room.current_round.player_b,
                    "scenario": room.current_round.scenario,
                    "choice_a": room.current_round.choice_a,
                    "choice_b": room.current_round.choice_b,
                    "resolved": room.current_round.resolved,
                },
                "history": None if not room.current_round else {
                    "a": room.last_choices(room.current_round.player_a, 5),
                    "b": room.last_choices(room.current_round.player_b, 5),
                },
                "rounds": {
                    "min": room.rounds_min,
                    "max": room.rounds_max,
                    "target": room.rounds_target_per_player,
                    "played": room.rounds_played,
                },
                "finished": room.finished,
                "winners": [
                    {"id": p.id, "name": p.name, "score": p.score} for p in room.winners()
                ] if room.finished else []
            }
        })
        while True:
            await ws.receive_text()  # keep alive, client doesn't need to send
    except WebSocketDisconnect:
        pass
    finally:
        sockets.discard(ws)
