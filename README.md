# Neon Flock

A flock of 600 birds that follows only 3 rules, swirling across the screen in neon.

Part of the **100 Days of Code** series by **Coding with Vishesh** (@codingwithvishesh).

## Tech
numpy + matplotlib

## Setup
```bash
pip install numpy matplotlib pillow imageio imageio-ffmpeg
```

## Run
```bash
python main.py
```

## Video (auto-saved)
When the run finishes, a vertical 1080x1920 (9:16) video named **neon_flock.mp4** is saved in this same folder, ready to upload as an Instagram Reel.
The footer "made with ❤️ codingwithvishesh" is already added at the bottom of the video.
No window opens. Rendering takes about 1.5 to 2 minutes and the terminal shows the progress (`Rendering frame 1/450 ...`).

## How it works
Every bird follows only three rules: stay close to the others, fly the same way, and don't crash. (Plus a slow invisible point they like to follow.) Nobody plans the swirl, but together the birds move like one living thing, the way starlings do.

## Settings (top of main.py)
- `BIRDS`: number of birds, `TRAIL`: length of the glowing tails
- `RADIUS`: how far a bird looks around
- `W_COHESION`, `W_ALIGN`, `W_SEPARATE`: strength of the 3 rules
- `W_LEADER`: how strongly the flock follows the invisible point
- `SECONDS`, `FPS`: length and smoothness of the video

## Follow
Instagram: @codingwithvishesh
