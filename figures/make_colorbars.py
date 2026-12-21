"""Colour maps and stand-alone colour bars for the post-fire forest state maps."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm, Normalize

RAMPS = {
    "greens":     ["#EAF6EE", "#C3E8CF", "#8FD3A8", "#4ABE7A", "#2F9762", "#22704E", "#1E5343"],
    "purples":    ["#F3EEF8", "#DCCDEB", "#C0A6DA", "#A07CC6", "#8233AF", "#64228A", "#451563"],
    "dark_blues": ["#E8EEF6", "#C3D3E8", "#94B0D4", "#5F88BB", "#246198", "#163F6B", "#0A2342"],
}
CMAPS = {name: LinearSegmentedColormap.from_list(name, cols) for name, cols in RAMPS.items()}

# (colour map, label, value range, extend) per forest state
BARS = [
    ("greens", "Forest persistence (%)", (0, 100), "neither"),
    ("purples", "Temporary forest loss (%)", (0, 100), "neither"),
    ("dark_blues", "Permanent forest loss (%)", (0, 50), "max"),   # rarely above 50 %
]


def add_colorbar(fig, rect, cmap_name, label, vmin, vmax, extend="neither", n_classes=None):
    """Horizontal colour bar in its own axes; n_classes gives a stepped bar matching a classified map."""
    cax = fig.add_axes(rect)
    cmap = CMAPS[cmap_name]
    if n_classes:
        bounds = [vmin + i * (vmax - vmin) / n_classes for i in range(n_classes + 1)]
        norm = BoundaryNorm(bounds, cmap.N, extend=extend)
    else:
        norm = Normalize(vmin, vmax)
    cb = fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal",
                      extend=extend, extendfrac=0.04)
    cb.set_label(label, fontsize=9, color="#191919", labelpad=4)
    cb.set_ticks(range(vmin, vmax + 1, 10 if vmax <= 50 else 20))
    cb.ax.tick_params(labelsize=8, colors="#444444", length=3, width=0.6)
    cb.outline.set_linewidth(0.6)
    cb.outline.set_edgecolor("#444444")
    return cb


if __name__ == "__main__":
    out = "/home/user/Fireseverity_assesment/figures"
    for stepped in (False, True):
        tag = "_stepped" if stepped else ""
        # all three stacked, for checking and for a shared figure legend
        fig = plt.figure(figsize=(3.4, 2.6), dpi=300)
        for k, (name, label, (lo, hi), ext) in enumerate(BARS):
            add_colorbar(fig, [0.08, 0.80 - k * 0.32, 0.84, 0.07], name, label, lo, hi, ext,
                         n_classes=10 if stepped else None)
        fig.savefig(f"{out}/colorbars_forest_states{tag}.png", facecolor="white", bbox_inches="tight")
        plt.close(fig)
        # one file per colour bar, to place under each map panel
        for name, label, (lo, hi), ext in BARS:
            fig = plt.figure(figsize=(3.4, 0.75), dpi=300)
            add_colorbar(fig, [0.08, 0.55, 0.84, 0.25], name, label, lo, hi, ext, n_classes=10 if stepped else None)
            for fmt in ("png", "pdf", "svg"):
                fig.savefig(f"{out}/colorbar_{name}{tag}.{fmt}", facecolor="white", transparent=(fmt == "svg"),
                            bbox_inches="tight")
            plt.close(fig)
    print("done")
