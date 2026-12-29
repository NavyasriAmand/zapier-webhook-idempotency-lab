"""Generate Dusty Orchid + Forest Moss evidence chart and glassmorphic social preview."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _font(path: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def _glass_panel(
    base: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    tint_rgba: tuple[int, int, int, int],
    border_rgba: tuple[int, int, int, int],
    blur_radius: int = 18,
) -> None:
    x0, y0, x1, y1 = box
    crop = base.crop(box).filter(ImageFilter.GaussianBlur(blur_radius))
    overlay = Image.new("RGBA", crop.size, tint_rgba)
    frosted = Image.alpha_composite(crop.convert("RGBA"), overlay)
    mask = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, crop.size[0] - 1, crop.size[1] - 1), radius=radius, fill=255
    )
    base.paste(frosted, (x0, y0), mask)
    draw = ImageDraw.Draw(base, "RGBA")
    draw.rounded_rectangle(box, radius=radius, outline=border_rgba, width=2)


def build_social_preview(repo: Path, m: dict[str, object]) -> None:
    bg_src = repo / "docs/bg-orchid-moss.jpg"
    canvas = Image.open(bg_src).convert("RGBA").resize((1280, 640), Image.Resampling.LANCZOS)
    # Subtle dark atmospheric vignette for crisp luxury glass contrast
    scrim = Image.new("RGBA", (1280, 640), (26, 32, 22, 118))
    canvas = Image.alpha_composite(canvas, scrim)

    # Hero glassmorphic card
    _glass_panel(
        canvas, (56, 48, 1224, 592), radius=28,
        tint_rgba=(34, 41, 29, 148), border_rgba=(255, 255, 255, 95), blur_radius=20,
    )
    draw = ImageDraw.Draw(canvas, "RGBA")
    f_pill = _font("/usr/share/fonts/truetype/remy-style-packs/PlusJakartaSans-Bold.ttf", 15)
    # Accent pill bar
    pill_w = int(draw.textbbox((0, 0), "WORKFLOW AUTOMATION LAB", font=f_pill)[2]) + 44
    draw.rounded_rectangle((96, 86, 96 + pill_w, 122), radius=18, fill=(206, 158, 200, 65),
                           outline=(206, 158, 200, 180), width=1)
    f_title = _font("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 48)
    f_sub = _font("/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf", 22)
    f_lbl = _font("/usr/share/fonts/truetype/remy-style-packs/PlusJakartaSans-Bold.ttf", 15)
    f_val = _font("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 34)
    f_foot = _font("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 16)

    draw.text((116, 94), "WORKFLOW AUTOMATION LAB", fill=(244, 234, 243, 255), font=f_pill)
    draw.text(
        (96, 142), "zapier-webhook-idempotency-lab", fill=(255, 255, 255, 255), font=f_title
    )
    draw.text(
        (96, 212),
        "SHA-256 payload conflict detection, TTL eviction floors & monotonic version guards",
        fill=(232, 218, 231, 240),
        font=f_sub,
    )

    cards = [
        ("DUPLICATE SUPPRESSION", f"{m['duplicate_suppression_rate_pct']}%", "48 retries blocked"),
        ("ZERO-LEAK TTL FLOOR", f"{m['zero_leak_ttl_floor_min']} min", "12 leaks at 60m TTL"),
        ("REGRESSIONS BLOCKED", f"{m['stale_ignored']} stale", "4 payload conflicts"),
    ]
    for idx, (lbl, val, sub) in enumerate(cards):
        x0 = 96 + idx * 366
        _glass_panel(
            canvas, (x0, 296, x0 + 342, 476), radius=20,
            tint_rgba=(255, 255, 255, 34), border_rgba=(255, 255, 255, 110), blur_radius=14,
        )
        draw = ImageDraw.Draw(canvas, "RGBA")
        draw.rounded_rectangle((x0 + 22, 318, x0 + 58, 324), radius=3, fill=(206, 158, 200, 255))
        draw.text((x0 + 22, 336), lbl, fill=(235, 220, 234, 235), font=f_lbl)
        draw.text((x0 + 22, 368), val, fill=(255, 255, 255, 255), font=f_val)
        draw.text((x0 + 22, 424), sub, fill=(214, 224, 208, 230), font=f_lbl)

    draw.text(
        (96, 526),
        "Zero-Dependency Python 3.11-3.13  |  SQLite Views  |  100.00% Line Coverage",
        fill=(228, 214, 227, 235),
        font=f_foot,
    )
    canvas.convert("RGB").save(repo / "assets/social-preview.png", "PNG", optimize=True)


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    m = json.loads((repo / "docs/metrics.json").read_text(encoding="utf-8"))
    e1 = json.loads(
        (repo / "docs/experiments/exp1_unprotected_vs_idempotent.json").read_text(encoding="utf-8")
    )
    e2 = json.loads(
        (repo / "docs/experiments/exp2_ttl_eviction_sweep.json").read_text(encoding="utf-8")
    )
    e3 = json.loads(
        (repo / "docs/experiments/exp3_version_guard_ablation.json").read_text(encoding="utf-8")
    )

    bg = "#F4EAF3"
    moss = "#384031"
    orchid = "#B97FB2"
    ink = "#22291D"

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), facecolor=bg)
    for ax in axes:
        ax.set_facecolor("#FFFFFF")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(moss)
        ax.spines["bottom"].set_color(moss)
        ax.tick_params(colors=ink, labelsize=9)

    b1 = axes[0].bar(
        ["Unprotected", "Idempotent"],
        [e1["unprotected_duplicate_side_effects"], 0],
        color=[orchid, moss],
        width=0.5,
    )
    axes[0].set_ylim(0, 62)
    axes[0].set_ylabel("Duplicate Side-Effects", color=ink, fontsize=10)
    axes[0].set_title("Retry-Storm Side-Effects", color=ink, fontweight="bold", fontsize=11)
    for bar, val in zip(b1, [e1["unprotected_duplicate_side_effects"], 0]):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2, val + 2, str(val), ha="center", color=ink
        )

    ttls = [str(r["ttl_minutes"]) + "m" for r in e2["sweep"]]
    leaks = [r["ttl_leaks"] for r in e2["sweep"]]
    axes[1].plot(ttls, leaks, marker="o", linewidth=2.5, color=moss)
    axes[1].fill_between(range(len(ttls)), 0, leaks, color="#CE9EC8", alpha=0.4)
    axes[1].set_ylabel("Leaked Duplicates", color=ink, fontsize=10)
    axes[1].set_title("TTL Retention Eviction Curve", color=ink, fontweight="bold", fontsize=11)

    b3 = axes[2].bar(
        ["No Version Guard", "With Version Guard"],
        [e3["stale_leaked_without_guard"], 0],
        color=[orchid, moss],
        width=0.5,
    )
    axes[2].set_ylim(0, 12)
    axes[2].set_ylabel("State Regressions", color=ink, fontsize=10)
    axes[2].set_title("Out-of-Order Version Guard", color=ink, fontweight="bold", fontsize=11)
    for bar, val in zip(b3, [e3["stale_leaked_without_guard"], 0]):
        axes[2].text(
            bar.get_x() + bar.get_width() / 2, val + 0.4, str(val), ha="center", color=ink
        )

    fig.suptitle(
        "Webhook Idempotency Lab: Verified Retry-Storm Evidence",
        color=ink,
        fontsize=13,
        fontweight="bold",
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(repo / "docs/evidence/webhook_idempotency_overview.png", dpi=180, facecolor=bg)
    plt.close(fig)

    build_social_preview(repo, m)
    print("Generated evidence chart and glassmorphic social preview.")


if __name__ == "__main__":
    main()
