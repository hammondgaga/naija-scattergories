# v0.1.0
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *

import json


class NaijaGame(gl.Contract):
    letter: str
    started: bool
    judged: bool
    player_answers: str
    scores: str

    def __init__(self, letter: str):
        self.letter = letter.upper()
        self.started = False
        self.judged = False
        self.player_answers = "{}"
        self.scores = "{}"

    @gl.public.write
    def start_game(self) -> None:
        self.started = True

    @gl.public.write
    def join_game(self) -> None:
        addr = str(gl.message.sender_address)
        players = json.loads(self.player_answers)
        assert self.started, "Game not started"
        assert addr not in players, "Already joined"
        players[addr] = []
        self.player_answers = json.dumps(players)

    @gl.public.write
    def submit_answers(self, animal: str, food: str, place: str, obj: str, crypto: str) -> None:
        addr = str(gl.message.sender_address)
        players = json.loads(self.player_answers)
        assert addr in players, "Call join_game first"
        assert not self.judged, "Already judged"
        players[addr] = [
            animal.strip().title(),
            food.strip().title(),
            place.strip().title(),
            obj.strip().title(),
            crypto.strip().title(),
        ]
        self.player_answers = json.dumps(players)

    @gl.public.write
    def judge_and_score(self) -> None:
        assert not self.judged, "Already judged"
        players = json.loads(self.player_answers)
        assert len(players) > 0, "No players"

        letter = self.letter
        lines = "\n".join(f"{a}: {v}" for a, v in players.items())

        prompt = f"""
You are judging a Scattergories word game. Letter: "{letter}".
Categories in order: Animal, Food, Place, Object, Crypto Term.

Players and their 5 answers:
{lines}

Rules:
- Each answer must start with "{letter}" AND be valid for its category.
- Unique valid answer = 10 pts. Shared valid answer = 5 pts each. Invalid = 0 pts.

Respond using ONLY the following format:
{{
"scores": {{
"PLAYER_ADDRESS": [animal_pts, food_pts, place_pts, object_pts, crypto_pts]
}}
}}
It is mandatory that you respond only using the JSON format above,
nothing else. Don't include any other words or characters,
your output must be only JSON without any formatting prefix or suffix.
This result should be perfectly parseable by a JSON parser without errors.
Use the exact player addresses from the input above.
Each score array must have exactly 5 integers.
"""

        def get_scores():
            result = gl.nondet.exec_prompt(prompt)
            result = result.replace("```json", "").replace("```", "")
            print(result)
            return result

        result = gl.eq_principle.prompt_comparative(
            get_scores, "The scores must be fair and consistent with the rules"
        )

        parsed = json.loads(result)
        self.scores = json.dumps(parsed["scores"])
        self.judged = True

    @gl.public.view
    def get_state(self) -> dict:
        players = json.loads(self.player_answers)
        return {
            "letter": self.letter,
            "started": self.started,
            "judged": self.judged,
            "player_count": len(players),
            "players": players,
            "scores": json.loads(self.scores),
        }
