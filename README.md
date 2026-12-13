# Village Evolution

Five villagers with random brains try to learn how not to starve.

## What it is

Village Evolution is a small simulation where five villagers make choices, grow and harvest crops, and try to stay alive. Their brains start with random weights, so their early decisions are not very good.

## How it works

Each villager senses a constant bias, their energy level, how much food they have, whether any crops are ripe, and whether any fields are empty. A small set of weights scores four possible actions: plant, harvest, eat, or rest. The highest-scoring action is chosen.

At the end of a generation, villagers are ranked by fitness: how long they lived, plus a bonus for food they harvested. The two fittest brains survive unchanged. The next two are made by crossover, choosing each weight from one of those parents, with a chance of mutation. One new villager gets a random brain.

## Features

- Live village visuals, crops, villagers, and their current actions
- Pause and play
- Adjustable simulation speed
- Automatic save and resume

## Install and run

Install Python, then run:

```bash
pip install pygame
python farm_evolution.py
```

The simulation saves its progress to `village_save.json` in the project folder. On the next launch, it resumes from that save.

## Controls

- **Space** or click the **Play/Pause** button: pause or resume
- **Up arrow**: increase simulation speed
- **Down arrow**: decrease simulation speed
- **Close the window**: save and exit

## Current status

Generation 1 villagers grow food but still starve. A marketplace is planned, not built yet.

## Demo

<!-- Add a demo GIF here -->

## Learning in public

I built this project with AI help while learning.
