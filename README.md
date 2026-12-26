# githon

A pixel-art python that grows and reacts to your daily GitHub activity, rendered as a looping GIF for your profile README.

<p align="center">
  <img src="assets/hero.gif" width="100%" alt="githon transparent preview" />
</p>

## Showcase

<table>
  <tr>
    <td align="center" width="33%">
      <img src="assets/sleep.gif" width="100%" alt="Sleeping mode" /><br />
      <sub><b>0 contributions:</b> Coils up and sleeps under <code>Zzz</code></sub>
    </td>
    <td align="center" width="33%">
      <img src="assets/night-bugs.gif" width="100%" alt="Night bug hunt" /><br />
      <sub><b>Bug fixes:</b> Hunts pixel bugs at night</sub>
    </td>
    <td align="center" width="33%">
      <img src="assets/evening-rust.gif" width="100%" alt="Evening Rust morph" /><br />
      <sub><b>Merged PR &amp; morphs:</b> Hunts a mouse in Rust theme</sub>
    </td>
  </tr>
</table>

## How it works

Every night, a GitHub Action analyzes your previous day's activity and pushes an updated animation loop to a dedicated `output` branch (keeping your `main` commit history clean):

| Yesterday's activity | Behavior |
| :--- | :--- |
| **0 contributions** | Coils up and sleeps under `Zzz` |
| **1–4 contributions** | Roams around your profile |
| **5+ contributions** | Spawns a green contribution square to eat |
| **Commits with `fix`, `bug`, `hotfix`** | Spawns pixel bugs (up to 3) for the python to hunt |
| **Merged Pull Request** | Spawns a pixel mouse |

* **Size & length:** Scales logarithmically with your total lifetime GitHub contributions.
* **Language morphs:** Automatically adapts its palette to your primary language (`Python`, `JavaScript`/`TypeScript`, `Rust`, `Go`/`C`/`C++`, or classic green).
* **Layout modes:** Choose between a native **transparent** overlay or a full pixel-art **scene** that shifts between night, morning, day, and evening based on your commit hours.

## Quick setup

1. Create `.github/workflows/githon.yml` in your profile repository (`username/username`):

```yaml
name: githon

on:
  schedule:
    - cron: "15 1 * * *"
  workflow_dispatch:

permissions:
  contents: write

jobs:
  draw:
    runs-on: ubuntu-latest
    steps:
      - uses: REvDl/githon@v1.0.0
        with:
          tz: 1
          bg: transparent
```

2. Go to the **Actions** tab, enable workflows if prompted, and run **githon** manually for the first time (this creates the `output` branch).
3. Embed the animation in your profile `README.md` (replace `<username>` with your GitHub handle):

```markdown
![githon](https://raw.githubusercontent.com/<username>/<username>/output/githon.gif)
```

## Action inputs

| Input | Default | Description |
| :--- | :--- | :--- |
| `user` | `${{ github.repository_owner }}` | GitHub username to track |
| `token` | `${{ github.token }}` | GitHub token for API queries and pushing |
| `tz` | `"0"` | Your UTC offset in hours (e.g., `1` for CET, `3` for UTC+3, `-5` for EST) |
| `bg` | `"transparent"` | Background mode: `transparent` or `scene` |
| `theme` | `"auto"` | Color palette: `auto`, `classic`, `python`, `js`, `rust`, or `go` |
| `border` | `"#30363d"` | 1px border hex color (`#RRGGBB`) for `scene` mode, or `none` |
| `branch` | `"output"` | Target branch for the generated GIF |
| `out` | `"githon.gif"` | Output filename inside the target branch |

## Local preview

Install `Pillow` and run the generator in demo mode:

```bash
pip install pillow
python githon.py --demo bugs --bg scene --lang Python
```

Available demo presets: `bugs`, `lucky`, `sleep`. You can also customize `--total <number>`, `--bg <transparent|scene>`, `--theme <auto|classic|python|js|rust|go>`, and `--border <#RRGGBB|none>`.

## License

Licensed under the [GNU General Public License v3.0](LICENSE).
