# githon

A pixel-art python that grows and reacts to your daily GitHub activity, rendered as a looping GIF for your profile README.

![githon](githon.gif)

## How it works

Every night, a GitHub Action analyzes your previous day's activity and generates a new animation loop into a separate `output` branch (keeping your `main` commit history clean):

| Yesterday's activity | Behavior |
| :--- | :--- |
| **0 contributions** | Coils up and sleeps under `Zzz` |
| **Commits with `fix`, `bug`, `hotfix`** | Spawns pixel bugs (up to 3) for the python to eat |
| **Merged Pull Request** | Spawns a pixel mouse |
| **5+ contributions** | Spawns a green contribution square |

* **Size & length:** Scales with your total lifetime GitHub contributions.
* **Background:** Changes dynamically between **night**, **morning**, **day**, and **evening** based on the hours you committed most.

## Setup for your profile

1. Copy `githon.py` and `.github/workflows/githon.yml` into your profile repository (`username/username`).
2. *(Optional)* Edit `--tz` in `.github/workflows/githon.yml` to match your UTC offset in hours (e.g., `1` for CET, `3` for UTC+3, `-5` for EST).
3. Go to the **Actions** tab, enable workflows if prompted, and run **githon** manually for the first time (this will create the `output` branch).
4. Embed the generated animation in your profile `README.md` (replace `<username>` with your GitHub username):
   ```markdown
   ![githon](https://raw/<username>/<username>/output/githon.gif)
   ```

## Local preview

Install `Pillow` and run the script in demo mode:

```bash
pip install pillow
python githon.py --demo bugs
```

Available demo presets: `bugs`, `lucky`, `sleep`. You can also pass `--total <number>` to preview different python sizes (e.g. `python githon.py --demo lucky --total 10000`).
