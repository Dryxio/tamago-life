#!/usr/bin/env python3
"""Preview Kodama half-block pixel art sprites in the terminal."""

# Each sprite is a grid of rows x cols. 0 = transparent.
# Positive numbers index into the palette for that state.
# Rendered using half-block characters: each char cell = 2 vertical pixels.

# Color palettes per state: index -> (r, g, b)
PALETTES = {
    "seed": {
        1: (220, 180, 100),  # amber body
        2: (180, 140, 70),   # darker amber
        3: (120, 180, 100),  # green sprout
        4: (160, 130, 80),   # shadow
    },
    "glowing": {
        1: (230, 240, 255),  # pale white body
        2: (200, 220, 230),  # light shadow
        3: (50, 55, 65),     # hollow eyes
        4: (255, 255, 255),  # bright highlight
        5: (100, 200, 180),  # teal aura
        6: (180, 200, 195),  # soft feature
        7: (150, 180, 170),  # feet/base
        8: (255, 220, 100),  # gold sparkle
    },
    "resting": {
        1: (160, 165, 175),  # dim grey body
        2: (130, 135, 150),  # darker grey
        3: (80, 80, 95),     # closed eyes
        4: (190, 195, 205),  # highlight
        5: (140, 145, 160),  # feet
        6: (220, 200, 100),  # firefly
    },
    "calling": {
        1: (255, 255, 255),  # bright white body
        2: (235, 225, 215),  # warm shadow
        3: (50, 50, 60),     # dark eyes
        4: (255, 255, 255),  # eye bright
        5: (255, 100, 80),   # coral red alarm
        6: (200, 200, 210),  # feet
        7: (255, 130, 110),  # warm flush
    },
}

# ── Sprites (each row = one pixel row, rendered 2 rows per terminal line) ──

SPRITES = {
    "Seed": {
        "palette": "seed",
        "grid": [
            [0,0,0,0,0,3,0,0,0,0],
            [0,0,0,0,3,3,0,0,0,0],
            [0,0,0,1,1,1,1,0,0,0],
            [0,0,1,1,2,1,1,1,0,0],
            [0,0,1,1,1,1,2,1,0,0],
            [0,0,1,2,1,1,1,1,0,0],
            [0,0,1,1,1,2,1,1,0,0],
            [0,0,0,1,4,1,4,0,0,0],
            [0,0,0,0,4,4,4,0,0,0],
            [0,0,0,0,0,0,0,0,0,0],
        ],
    },
    "Glowing (Active)": {
        "palette": "glowing",
        "grid": [
            [0,0,0,5,1,1,5,0,0,0],
            [0,0,1,1,1,1,1,1,0,0],
            [0,5,1,1,1,1,1,1,5,0],
            [0,1,1,3,1,1,3,1,1,0],
            [0,1,1,1,1,1,1,1,1,0],
            [0,1,1,1,6,6,1,1,1,0],
            [0,0,1,1,1,1,1,1,0,0],
            [0,0,0,1,1,1,1,0,0,0],
            [0,0,0,0,7,7,0,0,0,0],
            [0,0,0,0,0,0,0,0,0,0],
        ],
    },
    "Glowing Frame 2": {
        "palette": "glowing",
        "grid": [
            [0,0,8,1,1,1,1,0,0,0],
            [0,0,1,1,1,1,1,1,0,0],
            [0,1,1,1,1,1,1,1,1,0],
            [0,1,3,1,1,1,1,3,1,0],
            [0,1,1,1,1,1,1,1,1,0],
            [0,1,1,1,6,1,1,1,1,0],
            [0,0,1,1,1,1,1,1,0,0],
            [0,0,0,1,1,1,1,0,0,0],
            [0,0,0,7,0,0,7,0,0,0],
            [0,0,0,0,0,0,0,0,0,0],
        ],
    },
    "Glowing Frame 3": {
        "palette": "glowing",
        "grid": [
            [0,0,0,1,1,1,1,8,0,0],
            [0,0,1,1,1,1,1,1,0,0],
            [0,8,1,1,1,1,1,1,8,0],
            [0,1,1,3,1,1,3,1,1,0],
            [0,1,1,1,1,1,1,1,1,0],
            [0,1,1,6,6,1,1,1,1,0],
            [8,0,1,1,1,1,1,1,0,8],
            [0,0,0,1,1,1,1,0,0,0],
            [0,0,0,7,0,0,7,0,0,0],
            [0,0,0,0,0,0,0,0,0,0],
        ],
    },
    "Resting": {
        "palette": "resting",
        "grid": [
            [0,0,0,0,0,0,0,0,0,6],
            [0,0,0,1,1,1,0,0,0,0],
            [0,0,1,1,1,1,1,0,6,0],
            [0,0,1,3,3,3,3,0,0,0],
            [0,0,1,1,1,1,1,0,0,0],
            [0,0,2,1,1,1,2,0,0,6],
            [0,1,1,1,1,1,1,1,0,0],
            [0,1,1,1,1,1,1,1,0,0],
            [0,0,5,5,0,0,5,5,0,0],
            [0,0,0,0,0,0,0,0,0,0],
        ],
    },
    "Calling (Attention)": {
        "palette": "calling",
        "grid": [
            [0,0,0,1,1,1,1,0,0,0],
            [0,0,1,1,1,1,1,1,0,0],
            [0,1,1,1,1,1,1,1,1,0],
            [0,1,1,3,4,4,3,1,1,0],
            [0,7,1,1,1,1,1,1,7,0],
            [0,1,1,5,5,5,5,1,1,0],
            [0,1,1,1,5,5,1,1,1,0],
            [0,0,1,1,1,1,1,1,0,0],
            [0,0,0,6,0,0,6,0,0,0],
            [0,0,0,0,0,0,0,0,0,0],
        ],
    },
    "Calling Frame 2": {
        "palette": "calling",
        "grid": [
            [0,0,1,1,1,1,0,0,0,0],
            [0,1,1,1,1,1,1,0,0,0],
            [0,1,1,1,1,1,1,1,0,0],
            [0,1,3,4,4,3,1,1,0,0],
            [7,1,1,1,1,1,1,1,7,0],
            [0,1,5,5,5,5,1,1,0,0],
            [0,1,1,5,5,1,1,1,0,0],
            [0,0,1,1,1,1,1,0,0,0],
            [0,0,6,0,0,0,6,0,0,0],
            [0,0,0,0,0,0,0,0,0,0],
        ],
    },
    "Calling Frame 3": {
        "palette": "calling",
        "grid": [
            [0,0,0,0,1,1,1,1,0,0],
            [0,0,0,1,1,1,1,1,1,0],
            [0,0,1,1,1,1,1,1,1,0],
            [0,0,1,1,3,4,4,3,1,0],
            [0,7,1,1,1,1,1,1,1,7],
            [0,0,1,1,5,5,5,5,1,0],
            [0,0,1,1,1,5,5,1,1,0],
            [0,0,0,1,1,1,1,1,0,0],
            [0,0,0,6,0,0,0,6,0,0],
            [0,0,0,0,0,0,0,0,0,0],
        ],
    },
}


def rgb_fg(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def rgb_bg(r, g, b):
    return f"\033[48;2;{r};{g};{b}m"

RESET = "\033[0m"

def render_sprite(name, sprite_data):
    palette = PALETTES[sprite_data["palette"]]
    grid = sprite_data["grid"]
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0

    print(f"  {name}")
    print()

    # Render 2 pixel rows per terminal line using half-blocks
    for y in range(0, rows, 2):
        line = "  "
        for x in range(cols):
            top = grid[y][x] if y < rows else 0
            bot = grid[y + 1][x] if y + 1 < rows else 0

            if top == 0 and bot == 0:
                line += " "
            elif top == 0 and bot != 0:
                # Bottom pixel only: use lower half block with fg color
                r, g, b = palette[bot]
                line += f"{rgb_fg(r, g, b)}\u2584{RESET}"
            elif top != 0 and bot == 0:
                # Top pixel only: use upper half block with fg color
                r, g, b = palette[top]
                line += f"{rgb_fg(r, g, b)}\u2580{RESET}"
            else:
                # Both pixels: upper half = fg (top color), bg = bottom color
                tr, tg, tb = palette[top]
                br, bg_, bb = palette[bot]
                line += f"{rgb_fg(tr, tg, tb)}{rgb_bg(br, bg_, bb)}\u2580{RESET}"

        print(line)
    print()


def main():
    print()
    print("=" * 60)
    print("  KODAMA HALF-BLOCK PIXEL ART SPRITES")
    print("=" * 60)
    print()

    for name, data in SPRITES.items():
        render_sprite(name, data)

    print("Each sprite: 10x10 pixels rendered in 10 chars x 5 lines")
    print("Uses \u2580\u2584\u2588 half-block characters with fg+bg colors")
    print()

if __name__ == "__main__":
    main()
