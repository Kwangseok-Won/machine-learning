"""Build the local demo page of the lab kit (never published): one class replay and one live scene.

    python build_demo.py        # writes index.html and publish_files.json next to this file
    node ../check_lab_page.js index.html publish_files.json <scratch folder>

The page body is what a study page would carry; check_lab_page.js wraps it in the artifact skeleton and serves it
over http together with the supporting files, because fetch and WebAssembly do not work from file:// pages.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
sys.path.insert(0, str(LAB))
import embed  # noqa: E402

PAGE_STYLE = LAB.parent / "ch4" / "page" / "style.css"


def theme_tokens() -> str:
    """The light and dark token blocks at the top of the chapter-4 page's style.css."""
    css = PAGE_STYLE.read_text(encoding="utf-8")
    start = css.index(':root[data-theme="dark"]')
    return css[: css.index("}", start) + 1]


def other_scenes() -> None:
    """scenes.html: the three other live scenes (b19 with MuJoCo, b10 and b09 without), each in its page's block."""
    ch4, ch3, ch8 = embed.Kit("04-mujoco-basics"), embed.Kit("03-kinematics"), embed.Kit("08-kalman")
    blocks = [ch4.block(17, only=["b19_timestep.py"]), ch3.block(7, only=["b10_ik2_analytic.py"]),
              ch8.block(2, only=["b09_q_effect.py"])]
    for other in (ch3, ch8):
        ch4.used_scenes += [s for s in other.used_scenes if s not in ch4.used_scenes]
        ch4.used_recs += other.used_recs
    page = f"""<title>실험실 키트 시험: 실험 장면</title>
<style>
{theme_tokens()}
body {{ background: var(--paper); color: var(--ink); font-family: var(--body); line-height: 1.6; }}
main {{ max-width: 980px; margin: 0 auto; padding-block: 16px; padding-inline: 16px; }}
{ch4.style()}
</style>
<main>
<h1>실험실 키트 시험: 실험 장면 셋</h1>
<p>게시하지 않는 시험용 페이지입니다. b19_timestep(4장), b10_ik2_analytic(3장), b09_q_effect(8장)을 한 페이지에 넣었습니다.</p>
{chr(10).join(blocks)}
</main>
{ch4.scripts()}
"""
    (HERE / "scenes.html").write_text(page, encoding="utf-8", newline="\n")
    (HERE / "scenes_files.json").write_text(json.dumps(ch4.files(), indent=1), encoding="utf-8")
    print(f"scenes.html {len(page.encode('utf-8'))} bytes; supporting files: {', '.join(ch4.files())}")


def main() -> None:
    other_scenes()
    kit = embed.Kit("04-mujoco-basics")
    block = kit.block(16, only=["b14_actuators.py", "b15_position_kp.py"])
    page = f"""<title>실험실 키트 시험</title>
<style>
{theme_tokens()}
body {{ background: var(--paper); color: var(--ink); font-family: var(--body); line-height: 1.6; }}
main {{ max-width: 980px; margin: 0 auto; padding-block: 16px; padding-inline: 16px; }}
{kit.style()}
</style>
<main>
<h1>실험실 키트 시험 페이지</h1>
<p>게시하지 않는 시험용 페이지입니다. 4장 16차시 실험실 블록에서 3D 재생 하나(b14_actuators)와 실시간 실험 하나(b15_position_kp)만 넣었습니다.</p>
{block}
</main>
{kit.scripts()}
"""
    (HERE / "index.html").write_text(page, encoding="utf-8", newline="\n")
    (HERE / "publish_files.json").write_text(json.dumps(kit.files(), indent=1), encoding="utf-8")
    print(f"index.html {len(page.encode('utf-8'))} bytes; supporting files: {', '.join(kit.files())}")


if __name__ == "__main__":
    main()
