# Secret Agent RL — Grid Infiltration

## Overview

**Secret Agent RL** is a playable, educational reinforcement-learning game built with **Python** and **Pygame**. You control a secret agent on a partially hidden grid: every move reveals nearby tiles, updates your score, and leaves a **numeric reward** on each discovered cell so you can see how past decisions shaped returns.

The default mission loop is:

1. Explore an unknown facility (fog of war).
2. Recover **classified intel** and a **keycard** for the **locked door** separating wings.
3. Reach the **extraction** tile without running out of health or blowing your cover (optional stealth rules).
4. Maximize cumulative reward while surviving traps, cameras, guards, and (on higher difficulty) **moving patrols**.

## Features

- **Fog of war** with permanent discovery and per-tile **visit counts**.
- **Rich tile set**: corridors, walls, rewards, penalties, traps, static hazards, cameras, locked doors, keycards, healing, extraction, intel pickups, teleports, and patrol enemies (advanced difficulty).
- **Mission system** with inventory (intel + keycard) and optional **stealth** failure via alert level.
- **Tabular RL**: **Q-learning** and **SARSA**, epsilon-greedy exploration, Q-values in the HUD.
- **Modes**: manual play, manual with **greedy suggestions**, **autopilot** (learning on), **play with AI policy** (greedy moves), and **batched training** without hand moves.
- **Procedural maps** with **seeded** replayability, multiple **difficulties**, and adjustable **grid sizes**.

## Folder structure

```text
secret_agent_rl_game/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── assets/
│   └── (optional placeholders)
├── game/
│   ├── config.py
│   ├── constants.py
│   ├── environment.py
│   ├── tiles.py
│   ├── player.py
│   ├── mission.py
│   ├── enemies.py
│   ├── renderer.py
│   ├── ui.py
│   └── game_state.py
├── rl/
│   ├── base_agent.py
│   ├── q_learning.py
│   ├── sarsa.py
│   ├── policy.py
│   └── trainer.py
└── utils/
    ├── helpers.py
    └── map_generator.py
```

## Installation

1. Install **Python 3.10+** (3.11 recommended).
2. Create a virtual environment (recommended):

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## How to run

From this directory:

```bash
cd secret_agent_rl_game
python main.py
```

## Controls

### Main menu

| Key | Action |
|-----|--------|
| `1` / `2` / `3` | Difficulty: Recruit / Agent / Black Ops |
| `F1` / `F2` / `F3` | Map size: 12×12 / 14×14 / 18×18 |
| `[` / `]` | Decrease / increase random seed |
| `Q` / `W` | Algorithm: Q-learning / SARSA |
| `S` | Toggle stealth mission rules |
| `Enter` | Start game |

### In-game

| Key | Action |
|-----|--------|
| `↑` `↓` `←` `→` or `W` `A` `S` `D` | Move |
| `N` | Manual mode (no RL updates) |
| `M` | Manual + AI **suggestion** (Q-table learns from your moves) |
| `A` | Autopilot with exploration |
| `P` | AI play (greedy policy) |
| `T` | Training mode (batched headless episodes) |
| `R` | New mission / restart after game over |
| `Esc` | Back to menu |

## Game modes

- **Manual**: Human control only; fog-of-war exploration with no learning updates.
- **Manual + suggest**: Same as manual, plus greedy action hint and learning from your transitions.
- **Autopilot**: Agent moves with exploration; updates the Q-table online.
- **Play AI**: Greedy policy moves for evaluation-style play.
- **Train**: Runs several short episodes per tick using the trainer (fast policy updates).

## Reinforcement learning notes

- **State** is a compact tuple: grid position, intel/key flags, and binned health, energy, and alert.
- **Actions** are the four cardinal directions.
- **Rewards** combine movement costs, tile effects, and mission progress (see `game/environment.py`).
- **Q-learning** uses an off-policy max backup; **SARSA** bootstraps with the sampled next action for on-policy TD.

Inspect **Q(s,·)** and **Greedy** labels in the right-hand panel during play.

## Future improvements

- Deep Q-networks and convolutional encodings for larger maps.
- Partial observability with explicit belief states.
- Richer enemy AI and line-of-sight stealth.
- Save/load Q-tables and mission replays.
- Sound design and sprite sheets in `assets/`.

## License

Educational project — use and modify freely for learning.
