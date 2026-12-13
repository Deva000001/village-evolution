import json
import os
import random
import pygame

W, H, CELL = 20, 15, 36
DAY_LIMIT = 1500
FIELDS = [(x, y) for x in range(4, 16, 3) for y in range(3, 13, 3)]
NAMES = ["Deva", "Tharun", "Ajay", "Chaithra", "Vinnothna"]
SKINS = [(198, 134, 66), (224, 172, 105), (141, 85, 36)]
SHIRTS = [(214, 69, 65), (52, 110, 200), (240, 150, 40), (130, 80, 170), (30, 150, 140)]
THOUGHTS = {"plant": "sowing seeds", "harvest": "off to harvest", "eat": "hungry...", "rest": "chilling"}
ACTIONS = ["plant", "harvest", "eat", "rest"]


def random_brain():
    # one row of weights per action, one weight per thing the human senses
    return [[random.uniform(-1, 1) for _ in range(5)] for _ in ACTIONS]


def child(a, b):
    # take each weight from one parent, sometimes mutate it
    return [[random.choice(pair) + (random.gauss(0, 0.5) if random.random() < 0.15 else 0)
             for pair in zip(ra, rb)] for ra, rb in zip(a, b)]


class Human:
    def __init__(self, brain, name=None):
        self.brain = brain
        self.name = name or random.choice(NAMES)
        self.x, self.y = random.randrange(W), random.randrange(H)
        self.energy, self.food, self.age, self.harvested = 100, 2, 0, 0
        self.action = "rest"

    def walk_to(self, spots):
        tx, ty = min(spots, key=lambda s: abs(s[0] - self.x) + abs(s[1] - self.y))
        if self.x != tx:
            self.x += 1 if tx > self.x else -1
        elif self.y != ty:
            self.y += 1 if ty > self.y else -1
        return (self.x, self.y) == (tx, ty)

    def live(self, crops):
        ripe = [f for f in FIELDS if crops.get(f) == 0]
        empty = [f for f in FIELDS if f not in crops]
        senses = [1, 1 - self.energy / 100, min(self.food, 5) / 5, bool(ripe), bool(empty)]
        scores = [sum(w * s for w, s in zip(row, senses)) for row in self.brain]
        self.action = ACTIONS[scores.index(max(scores))]

        if self.action == "plant" and empty and self.walk_to(empty):
            crops[(self.x, self.y)] = 30          # days until ripe
        elif self.action == "harvest" and ripe and self.walk_to(ripe):
            del crops[(self.x, self.y)]
            self.food += 3
            self.harvested += 3
        elif self.action == "eat" and self.food > 0 and self.energy <= 75:
            self.food -= 1
            self.energy += 25

        self.energy -= 1
        self.age += 1

    def fitness(self):
        return self.age + 3 * self.harvested


def next_generation(humans):
    ranked = sorted(humans, key=Human.fitness, reverse=True)
    best = ranked[:2]
    brains = [h.brain for h in best]              # winners survive unchanged
    brains += [child(best[0].brain, best[1].brain) for _ in range(2)]
    brains.append(random_brain())                 # one newcomer for variety
    return [Human(b, best[i].name if i < 2 else None) for i, b in enumerate(brains)]


def text(screen, font, msg, x, y, color=(255, 255, 255)):
    img = font.render(msg, True, color)
    screen.blit(img, img.get_rect(center=(x, y)))


def draw_world(screen, font, humans, crops, day, frame, intro):
    screen.fill((126, 176, 85))
    for x in (40, 200, 520, 650):                      # huts
        pygame.draw.rect(screen, (222, 190, 140), (x, 36, 46, 34))
        pygame.draw.polygon(screen, (150, 70, 45), [(x - 8, 38), (x + 23, 10), (x + 54, 38)])
        pygame.draw.rect(screen, (90, 55, 30), (x + 17, 50, 12, 20))
    for f in FIELDS:
        x, y = f[0] * CELL, f[1] * CELL
        pygame.draw.rect(screen, (128, 88, 52), (x - 4, y - 4, CELL + 8, CELL + 8), border_radius=6)
        if f in crops:
            tall = 24 - crops[f] * 18 // 30
            stalk = (222, 180, 40) if crops[f] == 0 else (70, 140, 50)
            for sx in (8, 18, 28):
                pygame.draw.line(screen, stalk, (x + sx, y + 32), (x + sx, y + 32 - tall), 3)
                pygame.draw.circle(screen, stalk, (x + sx, y + 32 - tall), 4)

    alive = [(i, h) for i, h in enumerate(humans) if h.energy > 0 or intro]
    for i, h in alive:
        tx, ty = h.x * CELL + CELL // 2, h.y * CELL + CELL // 2
        px, py = getattr(h, "pos", (tx, ty))
        h.pos = px, py = px + (tx - px) * 0.3, py + (ty - py) * 0.3   # smooth walking
        swing = (frame // 3 % 2) * 8 - 4 if abs(tx - px) + abs(ty - py) > 2 else 3
        pygame.draw.ellipse(screen, (90, 130, 60), (px - 11, py + 13, 22, 7))
        for side in (-1, 1):
            pygame.draw.line(screen, (60, 45, 35), (px, py + 6), (px + side * swing, py + 17), 4)
            pygame.draw.line(screen, SKINS[i % 3], (px, py - 4), (px + side * 11, py + 5), 3)
        pygame.draw.rect(screen, SHIRTS[i], (px - 7, py - 7, 14, 15), border_radius=4)
        pygame.draw.circle(screen, SKINS[i % 3], (px, py - 14), 8)
        pygame.draw.circle(screen, (30, 20, 15), (px - 3, py - 15), 1)
        pygame.draw.circle(screen, (30, 20, 15), (px + 3, py - 15), 1)
        pygame.draw.rect(screen, (60, 60, 60), (px - 15, py - 28, 30, 4))
        pygame.draw.rect(screen, (90, 230, 90) if h.energy > 35 else (240, 80, 60),
                         (px - 15, py - 28, max(h.energy, 0) * 30 // 100, 4))
        text(screen, font, NAMES[i], px, py + 27)
        bubble = font.render(THOUGHTS[h.action], True, (30, 30, 30))
        box = bubble.get_rect(center=(px, py - 41))
        if not intro:
            pygame.draw.rect(screen, (255, 255, 255), box.inflate(10, 5), border_radius=8)
        if not intro:
            screen.blit(bubble, box)

    dusk = pygame.Surface((W * CELL, H * CELL), pygame.SRCALPHA)
    phase = (0 if intro else abs((day + 50) % 100 - 50) / 50)                  # 100 days per light cycle
    dusk.fill((15, 20, 70, int(90 * phase)))
    screen.blit(dusk, (0, 0))


SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "village_save.json")


def save(humans, crops, history, gen, day):
    data = {"humans": [vars(h) for h in humans], "crops": list(crops.items()),
            "history": history, "gen": gen, "day": day}
    with open(SAVE_FILE + ".tmp", "w") as file:
        json.dump(data, file)
    os.replace(SAVE_FILE + ".tmp", SAVE_FILE)     # never leaves a half-written save


def load():
    with open(SAVE_FILE) as file:
        data = json.load(file)
    humans = []
    for saved in data["humans"]:
        h = Human(saved["brain"])
        vars(h).update(saved)
        humans.append(h)
    crops = {tuple(spot): days for spot, days in data["crops"]}
    return humans, crops, data["history"], data["gen"], data["day"]


def main():
    pygame.init()
    screen = pygame.display.set_mode((W * CELL, H * CELL + 130))
    font = pygame.font.SysFont(None, 20)
    clock = pygame.time.Clock()
    humans = [Human(random_brain()) for _ in range(5)]
    crops, history, gen, day, speed = {}, [], 1, 0, 1
    frame = 0
    paused = intro = True
    for i, h in enumerate(humans):                     # line up for introductions
        h.x, h.y = 6 + 2 * i, 7
        vars(h).pop("pos", None)
    button = pygame.Rect(W * CELL - 100, H * CELL + 30, 90, 30)
    if os.path.exists(SAVE_FILE):
        humans, crops, history, gen, day = load()

    while True:
        for e in pygame.event.get():
            clicked = e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and button.collidepoint(e.pos)
            if clicked or (e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE):
                paused = not paused
                intro = False
            if e.type == pygame.QUIT:
                save(humans, crops, history, gen, day)
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_UP:
                speed = min(speed * 4, 1024)
            if e.type == pygame.KEYDOWN and e.key == pygame.K_DOWN:
                speed = max(speed // 4, 1)

        frame += not paused
        for _ in range(0 if paused else speed if speed > 1 else frame % 5 == 0):
            day += 1
            for f in crops:
                crops[f] = max(crops[f] - 1, 0)
            for h in humans:
                if h.energy > 0:
                    h.live(crops)
            if day >= DAY_LIMIT or all(h.energy <= 0 for h in humans):
                history.append(max(h.age for h in humans))
                humans, crops, gen, day = next_generation(humans), {}, gen + 1, 0
                save(humans, crops, history, gen, day)

        draw_world(screen, font, humans, crops, day, frame, intro)

        top = H * CELL
        pygame.draw.rect(screen, (25, 25, 25), (0, top, W * CELL, 130))
        info = f"Generation {gen}   Day {day}   Speed x{speed}  (UP / DOWN)   Graph: longest life"
        screen.blit(font.render(info, True, (255, 255, 255)), (10, top + 8))
        for i, age in enumerate(history[-140:]):
            pygame.draw.rect(screen, (240, 200, 40), (10 + i * 5, top + 125 - age // 16, 4, age // 16))

        pygame.draw.rect(screen, (240, 200, 40), button, border_radius=8)
        text(screen, font, "Play" if paused else "Pause", button.centerx, button.centery, (25, 25, 25))

        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()