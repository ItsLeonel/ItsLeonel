"""Render the profile typewriter SVGs. Durations below are in seconds."""

from pathlib import Path


PHRASES = (
    "Hola", "Soy Leonel Morales", "Estudiante de Ingeniería en Software",
    "Backend", "Frontend", "Automatización", "n8n", "AWS", "Software Architecture",
)
ASSETS = Path(__file__).resolve().parents[1] / "assets"


def timeline():
    time = 0
    slots = []
    steps = [(0, 0)]
    for phrase in PHRASES:
        start = time
        for length in range(1, len(phrase) + 1):
            time += 0.095
            steps.append((time, length))
        time += 2.0
        for length in reversed(range(len(phrase))):
            time += 0.055
            steps.append((time, length))
        time += 0.28
        slots.append((start, time))
    steps.append((time, 0))
    return time, slots, steps


def render(mobile):
    duration, slots, steps = timeline()
    width, height, x, size, advance = (410, 50, 21, 16, 9.45) if mobile else (960, 57, 235, 23, 13.8)
    times = ";".join(f"{t / duration:.7f}" for t, _ in steps)
    widths = ";".join(f"{n * advance:.2f}" for _, n in steps)
    def motion(attribute):
        return f'<animate attributeName="{attribute}" dur="{duration:.3f}s" repeatCount="indefinite" calcMode="discrete" values="{widths}" keyTimes="{times}"/>'
    words = []
    for phrase, (start, end) in zip(PHRASES, slots):
        states = [(0, "hidden"), (start, "visible"), (end, "hidden"), (duration, "hidden")]
        keys = dict(states)
        fractions = ";".join(f"{t / duration:.7f}" for t in keys)
        values = ";".join(keys.values())
        words.append(f'<text visibility="hidden" textLength="{len(phrase)*advance:.2f}" lengthAdjust="spacingAndGlyphs">{phrase}'
                     f'<animate attributeName="visibility" dur="{duration:.3f}s" repeatCount="indefinite" calcMode="discrete" values="{values}" keyTimes="{fractions}"/></text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
  <title id="title">Leonel’s introduction and learning interests: {", ".join(PHRASES)}.</title>
  <rect width="{width}" height="{height}" rx="10" fill="#0b1824"/>
  <path d="M1 9V{height-9}" stroke="#2ba8e7" stroke-width="3"/>
  <g transform="translate({x} {height*.65:.1f})" font-family="Consolas,'Courier New',monospace" font-size="{size}" fill="#65e7ee">
    <text aria-hidden="true">&gt;</text>
    <g transform="translate({advance*2})">
      <clipPath id="typed"><rect y="-30" height="40" width="0">{motion("width")}</rect></clipPath>
      <g clip-path="url(#typed)">{''.join(words)}</g>
      <rect x="0" y="{-size*.85:.1f}" width="2" height="{size}" fill="#78f3f2">{motion("x")}<animate attributeName="opacity" dur="1s" values="1;0;1" keyTimes="0;.55;1" calcMode="discrete" repeatCount="indefinite"/></rect>
    </g>
  </g>
</svg>
'''


if __name__ == "__main__":
    for name, mobile in (("typing.svg", False), ("typing-mobile.svg", True)):
        (ASSETS / name).write_text(render(mobile), encoding="utf-8")
