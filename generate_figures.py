"""Generate crisp, publication-grade 300 DPI figures sized for J.UCS (12.2 cm text width)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
RESULTS = json.loads((BASE_DIR / "results" / "summary.json").read_text(encoding="utf-8"))
FIG_DIR = BASE_DIR.parent / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.2,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.7,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

# Muted academic palette (colorblind-safe + legible in grayscale)
COLORS = {
    "RFC_Strict": "#111827",
    "Python_ipaddress": "#2563EB",
    "Winsock_inet_pton": "#0D9488",
    "NodeJS_net_isIPv4": "#65A30D",
    "Java_InetAddress_ofLiteral": "#D97706",
    "DotNet_IPAddress": "#DC2626",
    "Winsock_inet_aton": "#7C2D12",
}

SHORT_LABELS = {
    "Python_ipaddress": "Python\nipaddress",
    "Winsock_inet_pton": "Winsock\ninet_pton",
    "NodeJS_net_isIPv4": "Node.js\nnet.isIPv4",
    "Java_InetAddress_ofLiteral": "Java 25\nofLiteral",
    "DotNet_IPAddress": ".NET\nTryParse",
    "Winsock_inet_aton": "Winsock\ninet_aton",
}

# ---------- Figure 3: Acceptance count by category ----------
def make_fig3():
    by_cat = RESULTS["syntax"]["by_category"]
    cat_order = [
        ("S1_Canonical_Valid", "S1: Canonical\nValid (n=30)"),
        ("S2_Leading_Zero_Octal", "S2: Leading-Zero\n/ Octal (n=20)"),
        ("S3_Shorthand_Multipart", "S3: Shorthand\nMulti-Part (n=20)"),
        ("S4_Hex_Mixed_Base", "S4: Hex &\nMixed-Base (n=15)"),
        ("S5_Out_Of_Range", "S5: Out-of-\nRange (n=15)"),
        ("S6_Malformed_Delim_Misc", "S6: Malformed\n/ Delim (n=25)"),
    ]
    series = [
        ("Python_ipaddress", "Python / inet_pton / Node.js"),
        ("Java_InetAddress_ofLiteral", "Java 25 Inet4Address.ofLiteral"),
        ("DotNet_IPAddress", ".NET System.Net.IPAddress"),
        ("Winsock_inet_aton", "Winsock inet_aton"),
    ]
    # Verify Python == inet_pton == Node.js across all categories
    for ck, _ in cat_order:
        a = by_cat[ck]["accepted"]
        assert a["Python_ipaddress"] == a["Winsock_inet_pton"] == a["NodeJS_net_isIPv4"]

    x = np.arange(len(cat_order))
    w = 0.19
    fig, ax = plt.subplots(figsize=(6.4, 3.35), dpi=300)

    offsets = [-1.5 * w, -0.5 * w, 0.5 * w, 1.5 * w]
    hatches = ["", "//", "..", "xx"]
    bar_colors = ["#1D4ED8", "#D97706", "#DC2626", "#57534E"]

    for idx, ((key, label), off, col, ht) in enumerate(zip(series, offsets, bar_colors, hatches)):
        vals = [by_cat[ck]["accepted"][key] for ck, _ in cat_order]
        bars = ax.bar(x + off, vals, width=w, label=label, color=col, edgecolor="#222222", linewidth=0.5, hatch=ht, alpha=0.92)
        for b, v in zip(bars, vals):
            if v > 0:
                ax.text(b.get_x() + b.get_width() / 2, v + 0.5, str(v), ha="center", va="bottom", fontsize=6.2, color="#111111")

    # Mark RFC strict expected bars subtly as dashed top line per category
    rfc_expected = [30, 0, 0, 0, 0, 0]
    for i, exp in enumerate(rfc_expected):
        ax.plot([i - 0.42, i + 0.42], [exp, exp], color="#111827", linestyle="--", linewidth=1.0,
                label="RFC strict expected" if i == 0 else None)

    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in cat_order], fontsize=7.3)
    ax.set_ylabel("Accepted Test Vectors")
    ax.set_ylim(0, 35.5)
    ax.yaxis.grid(True, linestyle=":", linewidth=0.5, color="#BBBBBB")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("IPv4 Literal Acceptance by Syntax Category Across Six Validators (N = 125)", fontweight="bold", pad=8)
    ax.legend(loc="upper right", frameon=True, edgecolor="#CCCCCC", ncol=1)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig3_syntax_category_acceptance.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------- Figure 4: Pairwise disagreement matrix ----------
def make_fig4():
    validators = [
        "Python_ipaddress",
        "Winsock_inet_pton",
        "NodeJS_net_isIPv4",
        "Java_InetAddress_ofLiteral",
        "DotNet_IPAddress",
        "Winsock_inet_aton",
    ]
    pw = RESULTS["syntax"]["pairwise_disagreements"]
    mat = np.array([[pw[a][b] for b in validators] for a in validators], dtype=float)
    labels = [SHORT_LABELS[v] for v in validators]

    fig, ax = plt.subplots(figsize=(5.6, 4.1), dpi=300)
    im = ax.imshow(mat, cmap="YlOrRd", vmin=0, vmax=55)

    for i in range(len(validators)):
        for j in range(len(validators)):
            val = int(mat[i, j])
            txt_col = "white" if val >= 35 else "#111111"
            ax.text(j, i, str(val), ha="center", va="center", color=txt_col, fontsize=8.5, fontweight="bold" if i != j and val > 0 else "normal")

    ax.set_xticks(np.arange(len(validators)))
    ax.set_yticks(np.arange(len(validators)))
    ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_yticklabels(labels, fontsize=7.5)
    ax.set_title("Pairwise Disagreement Count Among Six IPv4 Validators (N = 125)", fontweight="bold", pad=10)

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Disagreeing vectors", fontsize=8)
    cbar.ax.tick_params(labelsize=7)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4_pairwise_disagreement_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------- Figure 5: Host-assignability oracle comparison ----------
def make_fig5():
    hs = RESULTS["host_assignability"]
    labels = [
        "RFC Classic\nHost Oracle\n(RFC 950/1812)",
        "RFC Modern\nHost + /31 P2P\n(incl. RFC 3021)",
        "Broadcast-Only\nModel (Missing\nNetwork-ID Check)",
        "Python\nIPv4Interface\n(Syntax+Mask Only)",
        "Python\nIPv4Network\n(strict=True)",
    ]
    accepted = [
        hs["rfc_classic_assignable"],
        hs["rfc_classic_assignable"] + hs["rfc_modern_p2p_diff_count"],
        hs["rfc_classic_assignable"] + hs["broadcast_only_model_false_accepts_vs_classic"],
        hs["python_ipv4interface_accepted"],
        hs["python_ipv4network_strict_accepted"],
    ]
    rejected = [hs["total_vectors"] - a for a in accepted]

    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(6.2, 3.25), dpi=300)
    b1 = ax.bar(x, accepted, width=0.58, color="#2563EB", edgecolor="#222222", linewidth=0.6, label="Accepted")
    b2 = ax.bar(x, rejected, width=0.58, bottom=accepted, color="#E5E7EB", edgecolor="#222222", linewidth=0.6, hatch="//", label="Rejected")

    for i, (a, r) in enumerate(zip(accepted, rejected)):
        ax.text(i, a / 2, str(a), ha="center", va="center", color="white", fontsize=7.8, fontweight="bold")
        if r >= 14:
            ax.text(
                i, a + r / 2, str(r), ha="center", va="center", color="#111111", fontsize=7.4, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="#F3F4F6", edgecolor="none", alpha=0.92),
            )
        else:
            ax.text(i, a + r + 3, str(r), ha="center", va="bottom", color="#111111", fontsize=7.0, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.0)
    ax.set_ylabel("Test Vectors (Total N = 203)")
    ax.set_ylim(0, 226)
    ax.yaxis.grid(True, linestyle=":", linewidth=0.5, color="#CCCCCC")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("Acceptance vs. Rejection Across Host-Assignability Corpus (N = 203)", fontweight="bold", pad=8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.01), ncol=2, frameon=False)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig5_host_assignability_breakdown.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------- Figure 6: Differential testing framework architecture ----------
def make_fig6():
    fig, ax = plt.subplots(figsize=(6.4, 2.95), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(-2, 43)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc="#F8FAFC", ec="#1E3A8A", lw=1.0, tc="#0F172A"):
        patch = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.6,rounding_size=1.2",
            facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
        )
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h - 2.7, title, ha="center", va="top", fontsize=7.2, fontweight="bold", color=tc, zorder=4)
        ax.text(x + w / 2, y + h / 2 - 2.3, body, ha="center", va="center", fontsize=6.1, color="#334155", linespacing=1.32, zorder=4)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.0, shrinkA=0, shrinkB=0, mutation_scale=10),
                    zorder=2)

    box(2, 22, 20, 15, "1. Test Corpus", "Syntax (N=125): S1–S6\nHost/Mask (N=203):\nH1 (/27), H2 (/0–/32),\nH3–H5 (RFC 1918/6890)", fc="#EFF6FF", ec="#1D4ED8")
    box(2, 3.5, 20, 13.5, "2. RFC Test Oracle", "Layer A: Canonical\ndotted-quad grammar\nLayer B: Host-assignability\n(RFC 950/1812/3021/6890)", fc="#F0FDF4", ec="#15803D")

    box(29, 22.5, 23, 14, "3a. Syntax Validators", "Python, Winsock aton/pton,\n.NET IPAddress, Node.js,\nJava 25 ofLiteral\n(+ canonical value probes)", fc="#FFFBEB", ec="#B45309")
    box(29, 3.5, 23, 13.5, "3b. OS & Model Checks", "Win 11 Settings vs ncpa.cpl\n(case study); IPv4Interface;\nIPv4Network(strict=True);\nbroadcast-only bug model", fc="#FEF2F2", ec="#B91C1C")

    box(59, 12, 18, 17, "4. Differential\nComparator", "Accept/reject\nmatrix; pairwise\ndisagreement;\nsilent semantic\nvalue mismatch", fc="#F5F3FF", ec="#6D28D9")
    box(83, 12, 15, 17, "5. Outputs &\nTaxonomy", "CSV/JSON logs;\n4-class defect\ntaxonomy;\nreproducible\nartifact bundle", fc="#F1F5F9", ec="#334155")

    arrow(22.6, 29.5, 28.4, 29.5)
    # Elbow from Test Corpus down-right into 3b cleanly between boxes
    ax.plot([22.6, 25.5, 25.5], [25.5, 25.5, 10.2], color="#334155", lw=1.0, zorder=2)
    arrow(25.5, 10.2, 28.4, 10.2)

    # Clean orthogonal bypass underneath box 3b from RFC Test Oracle to Differential Comparator
    ax.plot([12.0, 12.0, 68.0], [2.9, 0.2, 0.2], color="#15803D", lw=1.0, linestyle="--", zorder=2)
    arrow(68.0, 0.2, 68.0, 11.4)
    ax.text(40.0, -0.9, "Reference oracle expectations (Syntax + Host-Assignability)", ha="center", va="center",
            fontsize=6.0, color="#15803D", style="italic")

    arrow(52.6, 29.5, 58.4, 23.0)
    arrow(52.6, 10.2, 58.4, 17.5)
    arrow(77.6, 20.5, 82.4, 20.5)

    ax.text(50, 40.3, "Two-Layer RFC-Driven Differential Testing Architecture", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color="#0F172A")

    plt.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig6_architecture_diagram.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_fig3()
    make_fig4()
    make_fig5()
    make_fig6()
    print("Generated all 4 figures in", FIG_DIR)
