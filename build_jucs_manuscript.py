"""
Builds the J.UCS-formatted Word (.docx) and LaTeX (.tex) manuscripts directly
from the measured differential testing artifacts in artifact/results/.

Follows the official J.UCS (Journal of Universal Computer Science) Style Guide:
- Paper size: European A4 (210 mm x 297 mm)
- Margins: Left 4.6 cm, Right 4.2 cm, Top 3.7 cm, Bottom 6.6 cm (12.2 x 19.3 cm area)
- Single column, no running headers, review pagination in footer
- Serif font: Times New Roman
- Title: 14 pt bold, centered, Title Case, followed by 2 blank lines
- Authors: 10 pt centered; affiliations/ORCID/email: 9 pt centered; 3 blank lines
- Abstract:, Key Words:, Category: in 9 pt, bold inline labels, no line break after label
- Body text: 10 pt single-spaced, justified
- References: 9 pt, alphabetical order, bracketed [Author Year] identifiers
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Tuple

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "artifact"
RES = ART / "results"
FIG = ROOT / "figures"

SUMMARY = json.loads((RES / "summary.json").read_text(encoding="utf-8"))
SEMANTIC = json.loads((RES / "semantic_divergence.json").read_text(encoding="utf-8"))

SYN = SUMMARY["syntax"]
HOST = SUMMARY["host_assignability"]

TITLE = (
    "Differential Testing of IPv4 Input Validation and Host-Assignability "
    "Inconsistencies: From a Windows 11 Settings Case Study to Cross-Validator Analysis"
)

ABSTRACT_TEXT = (
    "Modern operating systems and software runtimes expose multiple interfaces and parsing "
    "libraries for the same IPv4 configuration domain, creating opportunities for validation "
    "inconsistency. Motivated by an empirical defect observed in Windows 11, where the modern "
    "Settings application accepts the /27 network identifier 192.168.1.0 as a static host "
    "address while rejecting the corresponding broadcast address 192.168.1.31 (and where the "
    "legacy Control Panel applet ncpa.cpl rejects both), this study presents a two-layer, "
    "RFC-driven differential testing framework for IPv4 validation. Layer A evaluates 125 "
    "syntax and representation test vectors across six widely deployed parsers (Python 3.9 "
    "ipaddress, Windows Winsock inet_aton, Winsock inet_pton, .NET Framework "
    "System.Net.IPAddress.TryParse, Node.js 26 net.isIPv4, and Java 25 Inet4Address.ofLiteral) "
    "plus 14 semantic resolution probes. Layer B evaluates 203 (IPv4, subnet mask) pairs "
    "spanning an exhaustive /27 sweep, all CIDR prefix lengths /0 through /32, RFC 1918 "
    "private boundaries, RFC 6890 special-purpose blocks, and invalid masks. On Layer A, "
    "54 of 125 vectors (43.2%) trigger inter-validator disagreement, including 6 vectors "
    "where Winsock inet_aton and .NET diverge from each other and 5 leading-zero probes "
    "where Java 25 produces a different resolved IPv4 address than Winsock and .NET "
    "(e.g., 0177.0.0.1 resolving to 177.0.0.1 versus 127.0.0.1). On Layer B, a "
    "broadcast-only validation model reproducing the observed Windows 11 asymmetry yields "
    "60 false accepts relative to classical RFC 950/1812 host rules, while Python "
    "IPv4Interface over-accepts 100 pairs because it checks syntax and mask validity "
    "rather than host assignability. We synthesize a four-class defect taxonomy and release "
    "a reproducible testing artifact, including optional isolated-VM scripts for extending "
    "empirical checks to operating system command-line interfaces."
)

KEYWORDS = (
    "differential testing, IPv4 validation, RFC oracle, cross-interface inconsistency, "
    "parser differential, Windows 11, software quality assurance"
)

CATEGORIES = "D.2.5, C.2.1, C.2.3, D.4"

# Verified references in strict alphabetical order by primary author's surname
REFERENCES: List[Tuple[str, str]] = [
    ("[Ali and Smith 2023]",
     'Ali, S., Smith, S. W.: "A Survey of Parser Differential Anti-Patterns"; Proc. IEEE Security and Privacy Workshops (SPW), LangSec (2023), doi:10.1109/SPW59333.2023.00016.'),
    ("[Arkko et al. 2010]",
     'Arkko, J., Cotton, M., Vegoda, L.: "IPv4 Address Blocks Reserved for Documentation"; RFC 5737, IETF (2010).'),
    ("[Baker 1995]",
     'Baker, F. (Ed.): "Requirements for IP Version 4 Routers"; RFC 1812, IETF (1995).'),
    ("[Berners-Lee et al. 2005]",
     'Berners-Lee, T., Fielding, R., Masinter, L.: "Uniform Resource Identifier (URI): Generic Syntax"; RFC 3986, IETF (2005).'),
    ("[Braden 1989]",
     'Braden, R. (Ed.): "Requirements for Internet Hosts - Communication Layers"; RFC 1122, IETF (1989).'),
    ("[Cheshire et al. 2005]",
     'Cheshire, S., Aboba, B., Guttman, E.: "Dynamic Configuration of IPv4 Link-Local Addresses"; RFC 3927, IETF (2005).'),
    ("[Cotton et al. 2013]",
     'Cotton, M., Vegoda, L., Bonica, R. (Ed.), Haberman, B.: "Special-Purpose IP Address Registries"; RFC 6890, BCP 153, IETF (2013).'),
    ("[Fuller and Li 2006]",
     'Fuller, V., Li, T.: "Classless Inter-domain Routing (CIDR): The Internet Address Assignment and Aggregation Plan"; RFC 4632, BCP 122, IETF (2006).'),
    ("[Jabiyev et al. 2021]",
     'Jabiyev, B., Sprecher, S., Onarlioglu, K., Kirda, E.: "T-Reqs: HTTP Request Smuggling with Differential Fuzzing"; Proc. ACM Conference on Computer and Communications Security (CCS) (2021), doi:10.1145/3460120.3485384.'),
    ("[Maxion and Reeder 2005]",
     'Maxion, R. A., Reeder, R. W.: "Improving User-Interface Dependability through Mitigation of Human Error"; Int. J. Human-Computer Studies, 63, 1-2 (2005), 25-50, doi:10.1016/j.ijhcs.2005.04.009.'),
    ("[McKeeman 1998]",
     'McKeeman, W. M.: "Differential Testing for Software"; Digital Technical Journal, 10, 1 (1998), 100-107.'),
    ("[Mogul 1984]",
     'Mogul, J. C.: "Broadcasting Internet Datagrams"; RFC 919, IETF (1984).'),
    ("[Mogul and Postel 1985]",
     'Mogul, J., Postel, J.: "Internet Standard Subnetting Procedure"; RFC 950, IETF (1985).'),
    ("[Postel 1981]",
     'Postel, J.: "Internet Protocol"; RFC 791, IETF (1981).'),
    ("[Reen and Rossow 2020]",
     'Reen, G. S., Rossow, C.: "DPIFuzz: A Differential Fuzzing Framework to Detect DPI Elusion Strategies for QUIC"; Proc. Annual Computer Security Applications Conference (ACSAC) (2020), doi:10.1145/3427228.3427662.'),
    ("[Rekhter et al. 1996]",
     'Rekhter, Y., Moskowitz, B., Karrenberg, D., de Groot, G. J., Lear, E.: "Address Allocation for Private Internets"; RFC 1918, BCP 5, IETF (1996).'),
    ("[Retana et al. 2000]",
     'Retana, A., White, R., Fuller, A., McPherson, D.: "Using 31-Bit Prefixes on IPv4 Point-to-Point Links"; RFC 3021, IETF (2000).'),
    ("[Xu and Zhou 2015]",
     'Xu, T., Zhou, Y.: "Systems Approaches to Tackling Configuration Errors: A Survey"; ACM Computing Surveys, 47, 4 (2015), Article 70, doi:10.1145/2791577.'),
    ("[Yang et al. 2011]",
     'Yang, X., Chen, Y., Eide, E., Regehr, J.: "Finding and Understanding Bugs in C Compilers"; Proc. 32nd ACM SIGPLAN Conf. on Programming Language Design and Implementation (PLDI) (2011), doi:10.1145/1993498.1993532.'),
    ("[Zheng et al. 2025]",
     'Zheng, M., Xie, D., Shi, Q., Wang, C., Zhang, X.: "Validating Network Protocol Parsers with Traceable RFC Document Interpretation"; Proc. ACM on Software Engineering (ISSTA) (2025), doi:10.1145/3728955.'),
]


def set_run_font(run, size_pt=10, bold=False, italic=False, name="Times New Roman", color=None):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), name)
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    set_run_font(run, size_pt=9)
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def set_table_borders_booktabs(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="111111"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="111111"/>'
        '<w:insideH w:val="single" w:sz="2" w:space="0" w:color="D1D5DB"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=55, bottom=55, left=70, right=70):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def add_body_p(doc, text: str, space_after=5, indent_first=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size_pt=10):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if indent_first:
        p.paragraph_format.first_line_indent = Cm(0.5)
    r = p.add_run(text)
    set_run_font(r, size_pt=size_pt)
    return p


def add_heading(doc, text: str, level: int = 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(text)
        set_run_font(r, size_pt=11, bold=True)
    else:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(text)
        set_run_font(r, size_pt=10, bold=True)
    return p


def add_caption(doc, text: str, is_table=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if not is_table else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(4 if not is_table else 7)
    p.paragraph_format.space_after = Pt(6 if not is_table else 3)
    if is_table:
        p.paragraph_format.keep_with_next = True
    # Bold prefix up to colon
    if ":" in text:
        prefix, rest = text.split(":", 1)
        r1 = p.add_run(prefix + ":")
        set_run_font(r1, size_pt=8.5, bold=True)
        r2 = p.add_run(rest)
        set_run_font(r2, size_pt=8.5)
    else:
        r = p.add_run(text)
        set_run_font(r, size_pt=8.5)
    return p


def add_styled_table(doc, headers: List[str], rows: List[List[str]], col_widths_cm: List[float], font_pt=7.6, alignments=None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders_booktabs(tbl)

    # Explicit tblGrid + tblW for exact 12.2 cm fit in Word/LibreOffice
    total_twips = int(round(sum(col_widths_cm) * 567))
    tblPr = tbl._tbl.tblPr
    tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_twips}" w:type="dxa"/>')
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    tblPr.append(tblW)
    tblPr.append(tblLayout)

    tblGrid = tbl._tbl.tblGrid
    if tblGrid is not None:
        for child in list(tblGrid):
            tblGrid.remove(child)
        for wcm in col_widths_cm:
            gc = parse_xml(f'<w:gridCol {nsdecls("w")} w:w="{int(round(wcm * 567))}"/>')
            tblGrid.append(gc)

    for j, h in enumerate(headers):
        cell = tbl.rows[0].cells[j]
        cell.width = Cm(col_widths_cm[j])
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(round(col_widths_cm[j] * 567))}" w:type="dxa"/>'))
        set_cell_shading(cell, "F3F4F6")
        set_cell_margins(cell, top=55, bottom=55, left=55, right=55)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = alignments[j] if alignments else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h)
        set_run_font(r, size_pt=font_pt, bold=True)

    # Bottom border on header row
    for j in range(len(headers)):
        tcPr = tbl.rows[0].cells[j]._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="111111"/>'
            '</w:tcBorders>'
        ))

    for i, rdata in enumerate(rows):
        row_obj = tbl.rows[i + 1]
        trPr = row_obj._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for j, val in enumerate(rdata):
            cell = row_obj.cells[j]
            cell.width = Cm(col_widths_cm[j])
            tcPr = cell._tc.get_or_add_tcPr()
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(round(col_widths_cm[j] * 567))}" w:type="dxa"/>'))
            set_cell_margins(cell, top=42, bottom=42, left=55, right=55)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = alignments[j] if alignments else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            set_run_font(r, size_pt=font_pt)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def add_bullet(doc, text: str, size_pt=9.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.55)
    p.paragraph_format.first_line_indent = Cm(-0.28)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.5)
    r = p.add_run("•  " + text)
    set_run_font(r, size_pt=size_pt)
    return p


def build_docx(output_path: Path):
    doc = Document()

    # Configure European A4 & exact J.UCS margins (12.2 x 19.3 cm printing area)
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(4.6)
    sec.right_margin = Cm(4.2)
    sec.top_margin = Cm(3.7)
    sec.bottom_margin = Cm(6.6)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.8)
    sec.different_first_page_header_footer = False

    # Ensure base Normal style is Times New Roman 10pt single-spaced
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)
    add_page_number_footer(sec)

    # ---------- Title (14 pt bold, centered) ----------
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.08
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(0)
    r_title = p_title.add_run(TITLE)
    set_run_font(r_title, size_pt=14, bold=True)

    # 2 blank lines after title (per J.UCS style guide)
    for _ in range(2):
        bl = doc.add_paragraph()
        bl.paragraph_format.space_before = Pt(0)
        bl.paragraph_format.space_after = Pt(0)
        set_run_font(bl.add_run(""), size_pt=10)

    # Author block (10 pt name, 9 pt affiliation/ORCID/email)
    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_after = Pt(2)
    set_run_font(p_auth.add_run("[First Name Last Name]"), size_pt=10, bold=True)

    p_aff = doc.add_paragraph()
    p_aff.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff.paragraph_format.line_spacing = 1.05
    p_aff.paragraph_format.space_after = Pt(0)
    r_aff = p_aff.add_run(
        "([Department / Study Program, University Name, City, Country]\n"
        "ORCID: [0000-0000-0000-0000]\n"
        "[author.email@university.ac.id])"
    )
    set_run_font(r_aff, size_pt=9)

    # 3 blank lines after author details (per J.UCS style guide)
    for _ in range(3):
        bl = doc.add_paragraph()
        bl.paragraph_format.space_before = Pt(0)
        bl.paragraph_format.space_after = Pt(0)
        set_run_font(bl.add_run(""), size_pt=9)

    # ---------- Abstract, Key Words, Category (9 pt bold inline labels) ----------
    def add_front_block(label: str, body: str, space_after=4):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        r_lbl = p.add_run(label + " ")
        set_run_font(r_lbl, size_pt=9, bold=True)
        r_body = p.add_run(body)
        set_run_font(r_body, size_pt=9)

    add_front_block("Abstract:", ABSTRACT_TEXT, space_after=4)
    add_front_block("Key Words:", KEYWORDS, space_after=3)
    add_front_block("Category:", CATEGORIES, space_after=10)

    # ---------- 1 Introduction ----------
    add_heading(doc, "1  Introduction", level=1)
    add_body_p(doc, (
        "Static IPv4 address configuration remains a routine task in enterprise network "
        "administration, virtualization labs, embedded systems, and computer networking "
        "education. Although IPv4 addressing and subnetting rules have been standardized "
        "for decades [Postel 1981; Mogul and Postel 1985; Baker 1995; Fuller and Li 2006], "
        "users rarely interact with the kernel network stack directly. Instead, they pass "
        "addresses and subnet masks through graphical user interfaces, command-line utilities, "
        "or programming language standard libraries. Each layer implements or wraps its own "
        "parsing and validation logic. When two interfaces targeting the same network stack "
        "disagree on whether an input is valid, the resulting cross-interface inconsistency "
        "causes misconfigurations, confusing error feedback, and subtle interoperability defects "
        "[Xu and Zhou 2015; Ali and Smith 2023]."
    ))
    add_body_p(doc, (
        "This study originated from a reproducible inconsistency observed in Windows 11. "
        "When configuring a static IPv4 address with subnet mask 255.255.255.224 (/27) on "
        "a VMware Network Adapter VMnet1 interface, the modern Windows 11 Settings application "
        "rejects the broadcast address 192.168.1.31 with a generic error message, yet accepts "
        "and persists the network identifier 192.168.1.0 as a host address. By contrast, the "
        "legacy Control Panel applet (ncpa.cpl) rejects both 192.168.1.0 and 192.168.1.31 "
        "under the same /27 mask. In isolation, that observation resembles a single user-interface "
        "bug report. Treated as a software engineering problem, however, it illustrates a broader "
        "defect class: validation logic rewritten across interface layers or runtime libraries "
        "diverges silently on boundary inputs because no shared, executable RFC oracle verifies "
        "consistency."
    ))
    add_body_p(doc, (
        "Rather than generalizing beyond our measured evidence, this paper separates what we "
        "directly observed in Windows 11 from a systematically executed differential testing "
        "experiment across six independent IPv4 parsers and a formalized host-assignability "
        "oracle. We address four research questions:"
    ))
    add_bullet(doc, "RQ1 (Case Study): How do the modern Windows 11 Settings application and the legacy Control Panel applet (ncpa.cpl) differ when validating boundary IPv4 host assignments for a /27 subnet?")
    add_bullet(doc, "RQ2 (Syntax & Semantic Divergence): On an identical corpus of 125 syntax vectors and 14 canonical resolution probes, where and how often do six widely deployed IPv4 parsers disagree with a strict RFC oracle and with one another?")
    add_bullet(doc, "RQ3 (Host-Assignability Gap): Across 203 (IPv4, mask) pairs covering an exhaustive /27 sweep, all prefix lengths /0 to /32, RFC 1918 private blocks, RFC 6890 special blocks, and invalid masks, how do standard-library abstractions and a broadcast-only bug model compare against formal RFC host-assignability rules?")
    add_bullet(doc, "RQ4 (Taxonomy & Tooling): What defect taxonomy organizes the observed inconsistencies, and how can a lightweight differential testing harness reproduce them automatically?")

    add_body_p(doc, (
        "The main contributions of this work are: (1) a documented cross-interface case study "
        "in Windows 11 comparing Settings against ncpa.cpl; (2) a two-layer RFC-based test "
        "oracle separating canonical dotted-quad syntax from unicast host assignability; "
        "(3) empirical differential testing results across Python 3.9, Windows Winsock "
        "(inet_aton and inet_pton), .NET Framework, Node.js 26, and Java 25, exposing both "
        "accept/reject divergence and silent resolved-value mismatch; and (4) a four-class "
        "defect taxonomy with an open, reproducible artifact bundle containing safe "
        "disposable-VM scripts for extending the evaluation to Windows and Linux CLI tools."
    ))

    # ---------- 2 Background and Related Work ----------
    add_heading(doc, "2  Background and Related Work", level=1)
    add_heading(doc, "2.1  IPv4 Syntax and Host-Assignability Standards", level=2)
    add_body_p(doc, (
        "Foundational IPv4 standards establish two distinct validation problems that software "
        "frequently conflates. First, syntax validation determines whether a character string "
        "represents a well-formed 32-bit IPv4 literal. While the historical BSD inet_aton "
        "convention tolerated 1-, 2-, and 3-part shorthand forms, octal leading zeros, and "
        "hexadecimal literals, modern URI and protocol grammar specifications restrict IPv4 "
        "literals to canonical dotted-quad decimal notation with four octets in 0..255 and no "
        "leading zeros [Berners-Lee et al. 2005]. Second, semantic host-assignability validation "
        "determines whether an address and subnet mask pair may be assigned to a unicast host "
        "interface."
    ))
    add_body_p(doc, (
        "Under classical subnetting [Mogul and Postel 1985] and router requirements [Baker 1995], "
        "each subnet reserves the all-zeros host portion as the network identifier and the "
        "all-ones host portion as the directed broadcast address [Mogul 1984]. Classless "
        "Inter-Domain Routing (CIDR) removed rigid classful boundaries while preserving "
        "network-prefix masking rules [Fuller and Li 2006]. A narrow operational exception "
        "appears in RFC 3021, which permits both addresses of a /31 prefix to function as "
        "unicast endpoints on point-to-point links without dedicated network or broadcast "
        "addresses [Retana et al. 2000]. In addition, host requirements [Braden 1989] and the "
        "IANA special-purpose registry [Cotton et al. 2013] carve out non-unicast-host ranges "
        "such as 0.0.0.0/8 (this host on this network), 127.0.0.0/8 (loopback), 224.0.0.0/4 "
        "(multicast), 240.0.0.0/4 (reserved), and 255.255.255.255/32 (limited broadcast). "
        "Private enterprise networks draw from RFC 1918 blocks [Rekhter et al. 1996], link-local "
        "autoconfiguration uses 169.254.0.0/16 [Cheshire et al. 2005], and documentation or "
        "testing examples rely on RFC 5737 blocks such as 192.0.2.0/24 [Arkko et al. 2010]."
    ))

    add_heading(doc, "2.2  Differential Testing and Parser Differentials", level=2)
    add_body_p(doc, (
        "Differential testing executes two or more comparable implementations on identical "
        "inputs and treats behavioral divergence as a candidate defect [McKeeman 1998]. "
        "Because it does not require manual expected outputs for every input, the technique "
        "scaled effectively to C compilers [Yang et al. 2011], QUIC packet processors "
        "[Reen and Rossow 2020], and HTTP request smuggling between proxies and origin servers "
        "[Jabiyev et al. 2021]. Recent work by Ali and Smith cataloged parser differential "
        "anti-patterns, showing that legacy compatibility flags, silent normalization, and "
        "divergent numeric radix rules create trust-boundary failures across chained software "
        "components [Ali and Smith 2023]. Most closely related to specification-driven testing, "
        "Zheng et al. introduced traceable RFC interpretation to extract testable constraints "
        "from protocol documents and identify network parser defects [Zheng et al. 2025]."
    ))

    add_heading(doc, "2.3  Configuration Errors and Interface Dependability", level=2)
    add_body_p(doc, (
        "Survey evidence indicates that configuration errors are a leading cause of software "
        "outages and that missing or inconsistent input validation allows invalid settings to "
        "propagate past user-facing tools [Xu and Zhou 2015]. From a human-computer interaction "
        "perspective, Maxion and Reeder demonstrated in Windows permission-configuration tasks "
        "that unclear interface constructs and poor feedback systematically induce errors that "
        "are often misattributed to users [Maxion and Reeder 2005]. When a modern configuration "
        "panel emits a vague message such as \"Check one or more settings and try again\" on a "
        "broadcast address while silently accepting a network identifier, it compounds both "
        "correctness risk and diagnostic difficulty for practitioners and students."
    ))

    # ---------- 3 Case Study: Windows 11 Settings vs. Control Panel ----------
    add_heading(doc, "3  Motivating Case Study: Windows 11 Settings vs. Control Panel", level=1)
    add_body_p(doc, (
        "The motivating observation occurred on a Windows 11 Pro 64-bit host (Build 26300) "
        "configuring the virtual adapter VMware Network Adapter VMnet1 (Manufacturer: Broadcom Inc., "
        "Driver version: 26.5.0.1, MAC: 00:50:56:C0:00:01). Under subnet mask 255.255.255.224 (/27), "
        "the 192.168.1.0/27 subnet contains 32 addresses: 192.168.1.0 is the network identifier, "
        "192.168.1.1 through 192.168.1.30 are the 30 usable host addresses, and 192.168.1.31 "
        "is the directed broadcast address [Mogul and Postel 1985; Fuller and Li 2006]."
    ))
    add_body_p(doc, (
        "Reproducing the configuration inside Settings > Network & internet > Advanced network "
        "settings > View additional properties (Edit IP assignment, Manual, IPv4 On, Gateway "
        "and DNS left blank) produces the asymmetric outcome documented in Figures 1 and 2: "
        "192.168.1.31/27 is rejected with a generic error (Figure 1), whereas 192.168.1.0/27 is "
        "accepted and persisted on VMnet1 (Figure 2)."
    ))

    p_f1 = doc.add_paragraph()
    p_f1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f1.paragraph_format.space_before = Pt(2)
    p_f1.paragraph_format.space_after = Pt(2)
    p_f1.paragraph_format.keep_with_next = True
    p_f1.add_run().add_picture(str(FIG / "fig1_win11_broadcast_rejected.png"), width=Cm(5.8))
    add_caption(doc, "Figure 1: Windows 11 Settings rejecting 192.168.1.31/27 (broadcast) with a generic error.")

    p_f2 = doc.add_paragraph()
    p_f2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f2.paragraph_format.space_before = Pt(2)
    p_f2.paragraph_format.space_after = Pt(2)
    p_f2.paragraph_format.keep_with_next = True
    p_f2.add_run().add_picture(str(FIG / "fig2_win11_network_id_accepted.png"), width=Cm(11.8))
    add_caption(doc, "Figure 2: Windows 11 Settings persisting 192.168.1.0/27 (network ID) on VMnet1.")

    add_body_p(doc, (
        "By contrast, entering the exact same two configurations in the legacy Control Panel "
        "applet (ncpa.cpl > Internet Protocol Version 4 (TCP/IPv4) Properties) rejects both "
        "addresses with explicit RFC-aligned diagnostics (Figures 3 and 4), stating that all "
        "bits in the host address portion are set to 0 (for 192.168.1.0) or set to 1 (for "
        "192.168.1.31)."
    ))

    # Side-by-side embedded Control Panel (ncpa.cpl) screenshots
    img_tbl = doc.add_table(rows=2, cols=2)
    img_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    img_tbl.autofit = False
    img_tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:bottom w:val="none"/><w:left w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))
    w_pair = [5.95, 5.95]
    for j, (path, cap) in enumerate([
        (FIG / "fig3_win11_ncpa_network_id_rejected.png",
         "Figure 3: Legacy Control Panel (ncpa.cpl) rejecting 192.168.1.0/27 (all host bits set to 0)."),
        (FIG / "fig4_win11_ncpa_broadcast_rejected.png",
         "Figure 4: Legacy Control Panel (ncpa.cpl) rejecting 192.168.1.31/27 (all host bits set to 1)."),
    ]):
        c_img = img_tbl.rows[0].cells[j]
        c_cap = img_tbl.rows[1].cells[j]
        c_img.width = Cm(w_pair[j])
        c_cap.width = Cm(w_pair[j])
        c_img._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(round(w_pair[j]*567))}" w:type="dxa"/>'))
        c_cap._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(round(w_pair[j]*567))}" w:type="dxa"/>'))
        set_cell_margins(c_img, top=30, bottom=25, left=40, right=40)
        set_cell_margins(c_cap, top=20, bottom=40, left=40, right=40)
        c_img.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        pi = c_img.paragraphs[0]
        pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pi.paragraph_format.space_after = Pt(0)
        pi.add_run().add_picture(str(path), width=Cm(5.55))
        pc = c_cap.paragraphs[0]
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.line_spacing = 1.0
        pc.paragraph_format.space_after = Pt(0)
        pfx, rst = cap.split(":", 1)
        set_run_font(pc.add_run(pfx + ":"), size_pt=8.0, bold=True)
        set_run_font(pc.add_run(rst), size_pt=8.0)

    sp_after = doc.add_paragraph()
    sp_after.paragraph_format.space_after = Pt(3)

    add_caption(doc, "Table 1: Observed IPv4 static-host validation behavior in Windows 11 interfaces for subnet 192.168.1.0/27 (mask 255.255.255.224).", is_table=True)
    add_styled_table(
        doc,
        headers=["Test Input", "Address Role", "RFC 950 / 1812", "Win 11 Settings", "Control Panel (ncpa.cpl)"],
        rows=[
            ["192.168.1.0", "Network ID (host bits = 0)", "Reject", "Accepted (saved)", "Rejected"],
            ["192.168.1.31", "Broadcast ID (host bits = 1)", "Reject", "Rejected (generic msg)", "Rejected"],
            ["192.168.1.1-30", "Usable host (expected)", "Accept", "Not re-tested*", "Not re-tested*"],
        ],
        col_widths_cm=[2.55, 2.95, 1.9, 2.5, 2.3],
        font_pt=7.7,
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER],
    )
    add_body_p(doc, (
        "*Note: Table 1 records only outcomes directly verified on the Windows 11 machine. "
        "Reproducing the same 192.168.1.0 and 192.168.1.31 entries in the legacy Control Panel "
        "applet (ncpa.cpl) rejects both addresses. We do not extrapolate to untested Windows "
        "11 builds or command-line interfaces; instead, Section 6 provides an isolated-VM "
        "collection script for verifying netsh and New-NetIPAddress."
    ), size_pt=8.5, space_after=5)

    add_body_p(doc, (
        "Two engineering observations stand out from Table 1. First, the Windows 11 Settings "
        "UI applies an asymmetric predicate: it blocks the all-ones host pattern (broadcast) "
        "but omits or weakens rejection of the all-zeros host pattern (network ID). Second, "
        "the error message shown for 192.168.1.31 (\"Can't save IP settings. Check one or more "
        "settings and try again.\") provides no diagnostic indication that the address equals "
        "the subnet broadcast address, violating established usability guidance for error "
        "prevention [Maxion and Reeder 2005]."
    ))

    # ---------- 4 Methodology ----------
    add_heading(doc, "4  Methodology: Two-Layer RFC-Driven Differential Testing", level=1)
    add_body_p(doc, (
        "To generalize the investigation rigorously beyond a single UI observation without "
        "fabricating unavailable cross-OS experiments, we designed a two-layer differential "
        "testing framework implemented in Python 3.9 with lightweight subprocess adapters "
        "(Figure 5). All automated experiments were executed locally on a read-only host "
        "environment (Windows 10 Home Single Language, Build 19045, Python 3.9.13, PowerShell "
        "5.1, Node.js v26.13.1, Oracle JDK 25.0.2) without modifying any active network adapter."
    ))

    p_f6 = doc.add_paragraph()
    p_f6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f6.paragraph_format.space_before = Pt(3)
    p_f6.paragraph_format.space_after = Pt(2)
    p_f6.paragraph_format.keep_with_next = True
    p_f6.add_run().add_picture(str(FIG / "fig6_architecture_diagram.png"), width=Cm(12.0))
    add_caption(doc, "Figure 5: Two-layer RFC-driven differential testing architecture separating syntax parsing (Layer A) from semantic host assignability (Layer B).")

    add_heading(doc, "4.1  Layer A: Syntax Corpus, Oracle, and Target Validators", level=2)
    add_body_p(doc, (
        "The Layer A oracle formalizes canonical dotted-quad IPv4 grammar [Berners-Lee et al. 2005]: "
        "a string is strictly valid if and only if it matches four decimal octets separated by "
        "single periods, contains no leading zeros on multi-digit octets, contains no leading "
        "or trailing whitespace or control characters, and has every octet in [0, 255]. During "
        "oracle verification, an initial regular expression using the $ anchor inadvertently "
        "accepted vector S109 (\"192.168.1.1\\n\") in Python because $ matches before a trailing "
        "newline; replacing re.match with re.fullmatch eliminated that oracle defect prior to "
        "final reporting."
    ))
    add_body_p(doc, (
        "The deterministic syntax corpus contains N = 125 vectors across six categories: "
        "S1 Canonical Valid (n = 30, including RFC 1918, RFC 5737, RFC 6890, and mask literals); "
        "S2 Leading-Zero / Octal (n = 20, e.g., 010.0.0.1, 192.168.1.08, 0377.0377.0377.0377); "
        "S3 Shorthand Multi-Part (n = 20, 1-, 2-, and 3-part BSD forms such as 127.1 and 3232235776); "
        "S4 Hexadecimal and Mixed-Base (n = 15, e.g., 0xc0a80101, 0177.0x0.0.1); "
        "S5 Out-of-Range (n = 15, octet or 32-bit overflows and negatives); and "
        "S6 Malformed / Delimiter / Miscellaneous (n = 25, empty strings, extra dots, whitespace, "
        "newlines, CIDR/port suffixes, zone IDs, and IPv6 literals)."
    ))
    add_body_p(doc, (
        "Each vector is evaluated by six real, independent implementations installed in the test "
        "environment: (1) Python 3.9 ipaddress.IPv4Address; (2) Windows Winsock socket.inet_aton "
        "(ws2_32.dll); (3) Windows Winsock socket.inet_pton(AF_INET, ...); (4) .NET Framework "
        "System.Net.IPAddress.TryParse (filtering for InterNetwork address family); (5) Node.js "
        "v26.13.1 net.isIPv4; and (6) Java 25 Inet4Address.ofLiteral (pure literal parser "
        "avoiding DNS lookup). In addition, 14 ambiguous probes are resolved to their canonical "
        "dotted-quad output across Winsock inet_aton, .NET, and Java 25 to detect silent "
        "semantic value divergence rather than only accept/reject disagreements."
    ))

    add_heading(doc, "4.2  Layer B: Host-Assignability Corpus and Reference Models", level=2)
    add_body_p(doc, (
        "Layer B evaluates N = 203 (IPv4, subnet mask) pairs organized into five groups: "
        "H1 Exhaustive /27 Case Study (n = 32, covering 192.168.1.0 through 192.168.1.31 with "
        "mask 255.255.255.224); H2 All CIDR Boundaries (n = 127, sampling network ID, first host, "
        "last host, and broadcast address for every prefix length from /0 to /32 on 192.0.2.0); "
        "H3 RFC 1918 Private Boundaries (n = 24, across /8, /12, /16, /24, /25, /26, /28, /29, "
        "and /30); H4 RFC 6890 Special-Purpose Blocks (n = 12, covering 0/8, 127/8, 169.254/16, "
        "224/4, 240/4, and 255.255.255.255/32); and H5 Non-Contiguous and Invalid Masks (n = 8, "
        "e.g., 255.255.0.255, 255.255.255.129, 0.255.255.255)."
    ))
    add_body_p(doc, (
        "We compare five decision predicates on all 203 pairs: (a) the RFC Classic Host Oracle "
        "enforcing canonical syntax, contiguous subnet masks, RFC 6890 exclusion, and rejection "
        "of all-zeros network IDs and all-ones broadcast addresses for /0 through /31 (while "
        "permitting /32 host routes); (b) the RFC Modern P2P Oracle, identical except that both "
        "addresses of a /31 prefix are permitted per RFC 3021 [Retana et al. 2000]; (c) Python "
        "ipaddress.IPv4Interface(ip/mask), representing a syntax-and-mask-only library parser; "
        "(d) Python ipaddress.IPv4Network(ip/mask, strict=True), which accepts only network IDs "
        "and rejects host bits; and (e) a Broadcast-Only Validation Model that formally encodes "
        "the asymmetric defect pattern observed in Windows 11 Settings (checking syntax, mask "
        "contiguity, and broadcast rejection while omitting the network-ID and special-block "
        "exclusion checks)."
    ))

    # ---------- 5 Empirical Results ----------
    add_heading(doc, "5  Empirical Results", level=1)
    add_heading(doc, "5.1  Layer A: Cross-Validator Syntax Discrepancies (RQ2)", level=2)
    add_body_p(doc, (
        f"Across the {SYN['total_vectors']} Layer A syntax vectors, "
        f"{SYN['disagreement_count']} vectors (43.2%) caused disagreement among the six "
        "validators. Table 2 summarizes acceptance counts, confusion-matrix metrics relative "
        "to the strict canonical RFC oracle (30 true-valid S1 vectors, 95 non-canonical vectors), "
        "and overall agreement rates."
    ))

    add_caption(doc, "Table 2: Layer A syntax validation outcomes across six real implementations against the canonical RFC oracle (N = 125).", is_table=True)
    v_order = [
        ("Python_ipaddress", "Python 3.9 ipaddress"),
        ("Winsock_inet_pton", "Winsock inet_pton"),
        ("NodeJS_net_isIPv4", "Node.js 26 net.isIPv4"),
        ("Java_InetAddress_ofLiteral", "Java 25 ofLiteral"),
        ("DotNet_IPAddress", ".NET IPAddress.TryParse"),
        ("Winsock_inet_aton", "Winsock inet_aton"),
    ]
    t2_rows = []
    for k, label in v_order:
        st = SYN["validators"][k]
        t2_rows.append([label, str(st["accepted"]), str(st["rejected"]), str(st["tp"]), str(st["fp"]), str(st["tn"]), str(st["fn"]), f"{st['agreement_with_rfc']:.1f}%"])
    add_styled_table(
        doc,
        headers=["Validator", "Acc.", "Rej.", "TP", "FP", "TN", "FN", "Agree."],
        rows=t2_rows,
        col_widths_cm=[4.2, 1.05, 1.05, 0.95, 0.95, 0.95, 0.95, 1.35],
        font_pt=7.7,
        alignments=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 7,
    )

    p_f3 = doc.add_paragraph()
    p_f3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f3.paragraph_format.space_after = Pt(2)
    p_f3.paragraph_format.keep_with_next = True
    p_f3.add_run().add_picture(str(FIG / "fig3_syntax_category_acceptance.png"), width=Cm(11.9))
    add_caption(doc, "Figure 6: Acceptance counts by syntax category across six IPv4 validators (N = 125). Dashed lines indicate strict canonical RFC expectations.")

    add_body_p(doc, (
        "All six implementations agree perfectly on S1 (30/30 canonical addresses accepted) and "
        "S5 (0/15 out-of-range numbers accepted). Divergence concentrates sharply in S2 "
        "(19/20 leading-zero vectors), S3 (20/20 shorthand multi-part vectors), S4 (12/15 "
        "hexadecimal/mixed-base vectors), and S6 (3/25 malformed delimiter vectors), as "
        "visualized in Figures 6 and 7."
    ))

    p_f4 = doc.add_paragraph()
    p_f4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f4.paragraph_format.space_after = Pt(2)
    p_f4.paragraph_format.keep_with_next = True
    p_f4.add_run().add_picture(str(FIG / "fig4_pairwise_disagreement_heatmap.png"), width=Cm(10.6))
    add_caption(doc, "Figure 7: Pairwise disagreement matrix among the six tested IPv4 validators (N = 125).")

    add_body_p(doc, (
        "Three specific discrepancies deserve attention because they affect real Windows and "
        "multi-runtime software stacks:"
    ))
    add_bullet(doc, "Winsock inet_aton vs. .NET Framework (6 pairwise disagreements): Although both accept 79/125 vectors (60.8% oracle agreement), they accept different subsets. Winsock inet_aton uniquely accepts trailing space, newline, and tab characters (S108, S109, S119) that all five other validators reject. Conversely, Winsock inet_aton rejects three encodings of 255.255.255.255 (0377.0377.0377.0377, 4294967295, and 0xffffffff) because legacy inet_aton/inet_addr reserves 0xFFFFFFFF as the INADDR_NONE error sentinel, whereas .NET accepts all three.")
    add_bullet(doc, "Java 25 Inet4Address.ofLiteral decimal leading-zero parsing: Unlike Winsock inet_aton and .NET, Java 25 accepts shorthand forms (20/20) and leading zeros (16/20) while rejecting all hexadecimal/mixed-base inputs (0/15). Critically, Java 25 accepts 192.168.1.08 and 192.168.1.09 (invalid octal digits) and rejects 0300.0250.01.01 (decimal 300 > 255), proving it strips leading zeros and parses octets in base 10.")
    add_bullet(doc, "Silent semantic value divergence: Table 3 reports the 14 resolution probes. On 5 leading-zero inputs, Winsock inet_aton and .NET resolve the exact same string to a completely different IPv4 address than Java 25. Most notably, 0177.0.0.1 resolves to loopback 127.0.0.1 in Winsock and .NET, but to public address 177.0.0.1 in Java 25; similarly, 012.012.012.012 resolves to private 10.10.10.10 versus public 12.12.12.12. Such cross-runtime disagreement is a textbook parser differential risk [Ali and Smith 2023].")

    add_caption(doc, "Table 3: Measured canonical resolution outcomes across three permissive IPv4 parsers on ambiguous probes.", is_table=True)
    t3_rows = []
    for r in SEMANTIC:
        status = "Value mismatch" if r["value_mismatch"] else ("Accept/Reject" if r["accept_reject_mismatch"] else "Identical")
        t3_rows.append([r["input"], r["winsock_inet_aton"], r["dotnet_ipaddress"], r["java25_ofLiteral"], status])
    add_styled_table(
        doc,
        headers=["Probe Input", "Winsock inet_aton", ".NET TryParse", "Java 25 ofLiteral", "Outcome"],
        rows=t3_rows,
        col_widths_cm=[2.65, 2.55, 2.45, 2.45, 2.1],
        font_pt=7.2,
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER],
    )

    add_heading(doc, "5.2  Layer B: Host-Assignability Evaluation (RQ3)", level=2)
    add_body_p(doc, (
        f"Table 4 and Figure 8 present the Layer B evaluation over {HOST['total_vectors']} "
        "(IPv4, subnet mask) pairs. Under the classical RFC 950/1812 oracle, 96 pairs are "
        "assignable unicast host configurations and 107 are non-assignable (network IDs, "
        "broadcast addresses, /0 default, /31 endpoints, RFC 6890 special blocks, or invalid "
        "masks). Under the modern RFC 3021-aware oracle, the two /31 point-to-point endpoints "
        "(192.0.2.0/31 and 192.0.2.1/31) become assignable, raising the total to 98."
    ))

    add_caption(doc, "Table 4: Layer B host-assignability acceptance counts by test category (N = 203).", is_table=True)
    hc = HOST["by_category"]
    cat_names = [
        ("H1_CaseStudy_27_Exhaustive", "H1: /27 Exhaustive"),
        ("H2_All_CIDR_Boundaries", "H2: /0-/32 Boundaries"),
        ("H3_Private_RFC1918", "H3: RFC 1918 Private"),
        ("H4_Special_RFC6890", "H4: RFC 6890 Special"),
        ("H5_Invalid_Masks", "H5: Invalid Masks"),
    ]
    t4_rows = []
    for ck, cname in cat_names:
        c = hc[ck]
        t4_rows.append([cname, str(c["total"]), str(c["rfc_classic_ok"]), str(c["rfc_p2p_ok"]), str(c["py_iface_ok"]), str(c["py_net_strict_ok"])])
    t4_rows.append([
        "Total",
        str(HOST["total_vectors"]),
        str(HOST["rfc_classic_assignable"]),
        str(HOST["rfc_classic_assignable"] + HOST["rfc_modern_p2p_diff_count"]),
        str(HOST["python_ipv4interface_accepted"]),
        str(HOST["python_ipv4network_strict_accepted"]),
    ])
    add_styled_table(
        doc,
        headers=["Category", "n", "RFC Classic", "RFC +/31", "IPv4Interface", "IPv4Network*"],
        rows=t4_rows,
        col_widths_cm=[3.95, 0.9, 1.75, 1.65, 1.95, 2.0],
        font_pt=7.5,
        alignments=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 5,
    )
    add_body_p(doc, "*IPv4Network evaluated with strict=True.", size_pt=8.2, space_after=4)

    p_f5 = doc.add_paragraph()
    p_f5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f5.paragraph_format.space_after = Pt(2)
    p_f5.paragraph_format.keep_with_next = True
    p_f5.add_run().add_picture(str(FIG / "fig5_host_assignability_breakdown.png"), width=Cm(11.9))
    add_caption(doc, "Figure 8: Acceptance versus rejection counts across the 203-vector host-assignability corpus for reference RFC oracles, Python abstractions, and the broadcast-only defect model.")

    add_body_p(doc, (
        "Three structural findings emerge from Layer B. First, Python's IPv4Interface accepts "
        f"{HOST['python_ipv4interface_accepted']}/203 pairs, over-accepting "
        f"{HOST['python_ipv4interface_over_accept_vs_classic']} non-assignable configurations "
        "relative to the classical RFC oracle because the abstraction checks only syntax and "
        "mask well-formedness. Developers who treat IPv4Interface construction as host "
        "validation inadvertently allow network IDs, broadcast addresses, and multicast/loopback "
        "blocks. Second, IPv4Interface accepts vector H203 (192.168.1.10 with mask "
        "0.255.255.255) by silently interpreting 0.255.255.255 as an inverted host/wildcard "
        "mask equivalent to /8 (netmask 255.0.0.0). Third, the broadcast-only model encoding "
        "the asymmetric check observed in Windows 11 Settings accepts "
        f"{HOST['broadcast_only_model_false_accepts_vs_classic']} non-assignable pairs relative "
        "to the classical oracle, including "
        f"{HOST['network_id_vectors_accepted_by_broadcast_only_model']} network-ID pairs "
        "(such as 192.168.1.0/27). Notably, Python's IPv4Network(..., strict=True) enforces "
        "the exact inverse contract by accepting only network IDs (47/203), illustrating why "
        "misapplying a network parser to host validation fails."
    ))

    # ---------- 6 Taxonomy, Recommendations, and Extension Harness ----------
    add_heading(doc, "6  Defect Taxonomy, Design Implications, and Artifact", level=1)
    add_body_p(doc, (
        "Synthesizing the Windows 11 case study with the 328 automated test vectors (125 syntax "
        "plus 203 host-assignability) yields a four-class taxonomy of IPv4 validation "
        "inconsistencies (Table 5)."
    ))

    add_caption(doc, "Table 5: Four-class taxonomy of IPv4 validation inconsistencies derived from empirical findings.", is_table=True)
    add_styled_table(
        doc,
        headers=["Class", "Defect Pattern", "Representative Evidence", "Primary Mitigation"],
        rows=[
            ["T1", "Asymmetric boundary check", "Win 11 Settings accepts 192.168.1.0/27, rejects 192.168.1.31/27; ncpa.cpl rejects both.", "Share one validator core across modern and legacy UIs."],
            ["T2", "Syntax/semantics conflation", "IPv4Interface accepts 100 non-assignable pairs; wildcard 0.255.255.255 parsed as /8.", "Separate literal parsing from explicit host-role predicates."],
            ["T3", "Legacy radix & shorthand drift", "0177.0.0.1 parses as 127.0.0.1 (Winsock/.NET) vs. 177.0.0.1 (Java 25); 6-vector inet_aton/.NET split.", "Mandate strict canonical dotted-quad grammar (no leading zeros)."],
            ["T4", "Sentinel & diagnostic opacity", "Winsock rejects 255.255.255.255 encodings; Win 11 emits generic save error without field reason.", "Return typed error codes citing failed rule (e.g., broadcast ID)."],
        ],
        col_widths_cm=[0.95, 2.75, 4.7, 3.8],
        font_pt=7.3,
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    add_body_p(doc, (
        "For operating system and enterprise software engineers, two practical guidelines follow "
        "directly from Table 5. First, modern UI rewrites (such as WinUI/XAML front-ends wrapping "
        "legacy Win32 networking stacks) should delegate validation to a single shared policy "
        "engine parameterized explicitly by deployment context (for instance, enabling RFC 3021 "
        "/31 endpoints only on point-to-point links rather than weakening general host checks). "
        "Second, validation error messages should identify both the offending field and the "
        "violated constraint (e.g., \"192.168.1.31 is the broadcast address for /27\"), reducing "
        "operator confusion and student misconceptions during subnetting instruction."
    ))
    add_body_p(doc, (
        "Reproducible Artifact and Optional Cross-OS Harness. All scripts, raw CSV/JSON logs, "
        "and figure generators (ipv4_oracle.py, dotnet_validator.ps1, node_validator.js, "
        "CheckIPv4.java, ResolveIPv4.java, semantic_divergence.py) are packaged in the "
        "companion artifact directory. To support future replication directly on operating system "
        "command-line interfaces without risking production hosts, the bundle also includes "
        "collect_os_interface_results.ps1 (for testing Windows netsh and New-NetIPAddress on an "
        "isolated disposable VM adapter, with a -WhatIfOnly dry-run flag) and "
        "collect_os_interface_results.sh (for testing Linux iproute2 on a dummy0 interface)."
    ))

    # ---------- 7 Threats to Validity ----------
    add_heading(doc, "7  Threats to Validity", level=1)
    add_body_p(doc, (
        "Internal validity: Automated syntax checks were executed against exact runtime versions "
        "(Python 3.9.13, PowerShell 5.1 / .NET Framework, Node.js v26.13.1, JDK 25.0.2, Windows "
        "10 Build 19045 Winsock) via repeatable scripts, and we caught and fixed an initial regex "
        "anchor bug ($ vs. \\Z) before producing reported numbers. However, the motivating "
        "Windows 11 GUI observations were recorded manually on a single VMnet1 adapter rather "
        "than via automated UI scripting across all 32 /27 addresses. External validity: Our "
        "automated Layer A and Layer B experiments test programming-language and OS socket "
        "libraries rather than directly mutating live Windows 11, macOS, or Linux network "
        "interfaces; consequently, we do not claim cross-OS CLI failure rates that were not "
        "executed. Construct validity: The classical RFC oracle treats /31 prefixes and RFC 6890 "
        "blocks (including 127.0.0.0/8) as non-assignable for general Ethernet host interfaces, "
        "which may differ from specialized loopback, point-to-point, or software-defined routing "
        "configurations. We mitigated this by explicitly reporting both classical (RFC 950/1812) "
        "and modern /31-aware (RFC 3021) oracle counts."
    ))

    # ---------- 8 Conclusion and Future Work ----------
    add_heading(doc, "8  Conclusion and Future Work", level=1)
    add_body_p(doc, (
        "This paper demonstrated how a focused Windows 11 UI anomaly (accepting 192.168.1.0/27 "
        "as a static host while rejecting 192.168.1.31/27, inconsistent with ncpa.cpl) reflects "
        "a wider class of specification-to-implementation validation defects. Through a "
        "two-layer, RFC-driven differential testing framework executed across six real IPv4 "
        "parsers (125 syntax vectors, 14 semantic probes) and 203 host-assignability pairs, we "
        "quantified inter-validator disagreement (43.2% of syntax vectors), documented silent "
        "semantic divergence on leading-zero addresses such as 0177.0.0.1 (127.0.0.1 vs. "
        "177.0.0.1), exposed wildcard-mask coercion in Python IPv4Interface, and measured the "
        "60 false accepts introduced by omitting network-ID and special-block checks."
    ))
    add_body_p(doc, (
        "Future work proceeds in three concrete directions: (1) executing the provided "
        "isolated-VM scripts across Windows 11 (netsh, New-NetIPAddress, Settings, ncpa.cpl) "
        "and Ubuntu Linux (ip addr, nmcli) to produce an exhaustive cross-OS matrix; "
        "(2) extending the two-layer RFC oracle to IPv6 address compression, link-local zone "
        "identifiers, and gateway-in-subnet consistency checks; and (3) reporting reproducible "
        "asymmetric findings via Windows Feedback Hub and upstream runtime issue trackers."
    ))

    # ---------- Declarations ----------
    add_heading(doc, "Data and Artifact Availability", level=1)
    add_body_p(doc, (
        "All Python, PowerShell, Node.js, and Java scripts, generated test corpora, raw CSV/JSON "
        "outputs, and optional VM harnesses used in this study are available in the companion "
        "artifact archive [insert public GitHub or Zenodo URL prior to submission]."
    ), size_pt=9.5, space_after=4)

    add_heading(doc, "Acknowledgements", level=1)
    add_body_p(doc, (
        "[Optional: Insert funding grant or institutional support statement here, or state "
        "that this research received no external funding.]"
    ), size_pt=9.0, space_after=6)

    # ---------- References (9 pt, alphabetical, bracketed labels) ----------
    add_heading(doc, "References", level=1)
    for tag, citation in REFERENCES:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.75)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2.2)
        r_tag = p.add_run(tag + " ")
        set_run_font(r_tag, size_pt=9, bold=False)
        r_cit = p.add_run(citation)
        set_run_font(r_cit, size_pt=9)

    doc.save(str(output_path))
    print(f"Saved DOCX: {output_path}")


def build_latex(output_path: Path):
    def esc(s: str) -> str:
        return (
            s.replace("\\", r"\textbackslash{}")
             .replace("&", r"\&")
             .replace("%", r"\%")
             .replace("_", r"\_")
             .replace("#", r"\#")
             .replace("$", r"\$")
        )

    ref_items = "\n".join(
        f"\\item[{tag}] {esc(cit)}" for tag, cit in REFERENCES
    )
    t2_lines = "\n".join(
        f"{esc(lbl)} & {SYN['validators'][k]['accepted']} & {SYN['validators'][k]['rejected']} & "
        f"{SYN['validators'][k]['tp']} & {SYN['validators'][k]['fp']} & {SYN['validators'][k]['tn']} & "
        f"{SYN['validators'][k]['fn']} & {SYN['validators'][k]['agreement_with_rfc']:.1f}\\% \\\\"
        for k, lbl in [
            ("Python_ipaddress", "Python 3.9 ipaddress"),
            ("Winsock_inet_pton", "Winsock inet_pton"),
            ("NodeJS_net_isIPv4", "Node.js 26 net.isIPv4"),
            ("Java_InetAddress_ofLiteral", "Java 25 ofLiteral"),
            ("DotNet_IPAddress", ".NET IPAddress.TryParse"),
            ("Winsock_inet_aton", "Winsock inet_aton"),
        ]
    )
    t3_lines = "\n".join(
        f"{esc(r['input'])} & {esc(r['winsock_inet_aton'])} & {esc(r['dotnet_ipaddress'])} & {esc(r['java25_ofLiteral'])} & "
        f"{'Value mismatch' if r['value_mismatch'] else ('Accept/Reject' if r['accept_reject_mismatch'] else 'Identical')} \\\\"
        for r in SEMANTIC
    )
    hc = HOST["by_category"]
    t4_lines = "\n".join(
        f"{esc(cname)} & {hc[ck]['total']} & {hc[ck]['rfc_classic_ok']} & {hc[ck]['rfc_p2p_ok']} & {hc[ck]['py_iface_ok']} & {hc[ck]['py_net_strict_ok']} \\\\"
        for ck, cname in [
            ("H1_CaseStudy_27_Exhaustive", "H1: /27 Exhaustive"),
            ("H2_All_CIDR_Boundaries", "H2: /0-/32 Boundaries"),
            ("H3_Private_RFC1918", "H3: RFC 1918 Private"),
            ("H4_Special_RFC6890", "H4: RFC 6890 Special"),
            ("H5_Invalid_Masks", "H5: Invalid Masks"),
        ]
    )

    tex = rf"""% J.UCS-compatible LaTeX manuscript (A4, 12.2 x 19.3 cm printing area)
% For camera-ready submission, replace geometry/article with the official jucs2e.sty template.
\documentclass[10pt,a4paper]{{article}}
\usepackage[a4paper,left=4.6cm,right=4.2cm,top=3.7cm,bottom=6.6cm]{{geometry}}
\usepackage{{times}}
\usepackage{{graphicx}}
\usepackage{{booktabs}}
\usepackage{{array}}
\usepackage{{url}}
\pagestyle{{plain}} % Review draft: keep page numbers; remove for final J.UCS camera-ready

\begin{{document}}
\begin{{center}}
{{\fontsize{{14}}{{16}}\selectfont\bfseries {esc(TITLE)}\par}}
\vspace{{2\baselineskip}}
{{\normalsize\bfseries [First Name Last Name]\par}}
{{\small ([Department / Study Program, University Name, City, Country]\\
ORCID: [0000-0000-0000-0000]\\
{{[author.email@university.ac.id]}})\par}}
\end{{center}}
\vspace{{3\baselineskip}}

{{\small
\noindent\textbf{{Abstract:}} {esc(ABSTRACT_TEXT)}\par
\vspace{{4pt}}
\noindent\textbf{{Key Words:}} {esc(KEYWORDS)}\par
\vspace{{3pt}}
\noindent\textbf{{Category:}} {esc(CATEGORIES)}\par
}}

\section{{Introduction}}
Static IPv4 address configuration remains a routine task in enterprise network administration, virtualization labs, embedded systems, and computer networking education. Although IPv4 addressing and subnetting rules have been standardized for decades [Postel 1981; Mogul and Postel 1985; Baker 1995; Fuller and Li 2006], users interact through graphical user interfaces, command-line utilities, and standard libraries that implement separate parsing and validation logic. When two interfaces targeting the same network stack disagree, the resulting cross-interface inconsistency produces misconfigurations and confusing diagnostics [Xu and Zhou 2015; Ali and Smith 2023].

This study originates from an empirical Windows 11 inconsistency on \texttt{{VMware Network Adapter VMnet1}} with subnet mask \texttt{{255.255.255.224}} (/27): Windows 11 Settings rejects the broadcast address \texttt{{192.168.1.31}} with a generic error while accepting and saving the network ID \texttt{{192.168.1.0}}, whereas the legacy Control Panel applet (\texttt{{ncpa.cpl}}) rejects both. We formalize this observation as a two-layer, RFC-driven differential testing study answering four research questions (RQ1--RQ4) and releasing a reproducible artifact bundle.

\section{{Background and Related Work}}
IPv4 validation combines two distinct problems: (1) canonical dotted-quad syntax checking [Berners-Lee et al. 2005], and (2) semantic host-assignability checking under classical subnetting [Mogul and Postel 1985; Mogul 1984; Baker 1995], CIDR [Fuller and Li 2006], the RFC 3021 /31 point-to-point exception [Retana et al. 2000], host requirements [Braden 1989], private blocks [Rekhter et al. 1996], link-local addresses [Cheshire et al. 2005], documentation blocks [Arkko et al. 2010], and special-purpose registries [Cotton et al. 2013]. Differential testing [McKeeman 1998] has exposed behavioral bugs in compilers [Yang et al. 2011], QUIC [Reen and Rossow 2020], HTTP parsers [Jabiyev et al. 2021], and RFC-driven protocol implementations [Zheng et al. 2025]. Parser differential anti-patterns [Ali and Smith 2023], configuration error surveys [Xu and Zhou 2015], and Windows UI dependability research [Maxion and Reeder 2005] frame the practical impact of inconsistent validation feedback.

\section{{Motivating Case Study: Windows 11 Settings vs.\ Control Panel}}
On Windows~11 Pro 64-bit (Build~26300) with \texttt{{VMware Network Adapter VMnet1}} (Broadcom Inc., Driver 26.5.0.1, MAC \texttt{{00:50:56:C0:00:01}}), configuring \texttt{{192.168.1.31/27}} in Windows 11 Settings fails with ``Can't save IP settings. Check one or more settings and try again.'' (Figure~1), while \texttt{{192.168.1.0/27}} is accepted and persisted (Figure~2). In contrast, \texttt{{ncpa.cpl}} rejects both with explicit host-bit diagnostics (Figures~3--4).

\begin{{figure}}[htbp]
\centering
\includegraphics[width=0.46\textwidth]{{figures/fig1_win11_broadcast_rejected.png}}
\caption{{Windows 11 Settings rejecting 192.168.1.31/27 with a generic error.}}
\end{{figure}}

\begin{{figure}}[htbp]
\centering
\includegraphics[width=0.96\textwidth]{{figures/fig2_win11_network_id_accepted.png}}
\caption{{Windows 11 Settings persisting 192.168.1.0/27 on VMnet1.}}
\end{{figure}}

\begin{{figure}}[htbp]
\centering
\includegraphics[width=0.46\textwidth]{{figures/fig3_win11_ncpa_network_id_rejected.png}}\hfill
\includegraphics[width=0.46\textwidth]{{figures/fig4_win11_ncpa_broadcast_rejected.png}}
\caption{{Left (Fig.~3): Legacy Control Panel (\texttt{{ncpa.cpl}}) rejecting 192.168.1.0/27 (all host bits 0). Right (Fig.~4): \texttt{{ncpa.cpl}} rejecting 192.168.1.31/27 (all host bits 1).}}
\end{{figure}}

\section{{Methodology}}
We implement a two-layer differential testing architecture (Figure~5) locally on Windows 10 Build 19045 (Python 3.9.13, PowerShell 5.1, Node.js v26.13.1, Oracle JDK 25.0.2). Layer~A tests $N=125$ syntax vectors across six real parsers plus 14 semantic resolution probes. Layer~B tests $N=203$ (IPv4, mask) pairs against classical RFC 950/1812 rules, RFC 3021 /31 rules, Python \texttt{{IPv4Interface}}, Python \texttt{{IPv4Network(strict=True)}}, and a broadcast-only defect model.

\begin{{figure}}[htbp]
\centering
\includegraphics[width=0.98\textwidth]{{figures/fig6_architecture_diagram.png}}
\caption{{Two-layer RFC-driven differential testing architecture.}}
\end{{figure}}

\section{{Empirical Results}}
On Layer~A, {SYN['disagreement_count']}/{SYN['total_vectors']} vectors (43.2\%) triggered disagreement (Table~2, Figures~6--7). Notably, Winsock \texttt{{inet\_aton}} and .NET disagree on 6 vectors, while Java~25 \texttt{{Inet4Address.ofLiteral}} parses leading zeros in base~10 rather than octal, creating silent semantic value mismatches (Table~3).

\begin{{table}}[htbp]
\centering
\caption{{Layer A syntax validation outcomes ($N=125$).}}
\scriptsize
\begin{{tabular}}{{lccccccc}}
\toprule
Validator & Acc. & Rej. & TP & FP & TN & FN & Agree. \\
\midrule
{t2_lines}
\bottomrule
\end{{tabular}}
\end{{table}}

\begin{{figure}}[htbp]
\centering
\includegraphics[width=0.98\textwidth]{{figures/fig3_syntax_category_acceptance.png}}
\caption{{Acceptance counts by syntax category ($N=125$).}}
\end{{figure}}

\begin{{figure}}[htbp]
\centering
\includegraphics[width=0.86\textwidth]{{figures/fig4_pairwise_disagreement_heatmap.png}}
\caption{{Pairwise disagreement matrix among six IPv4 validators ($N=125$).}}
\end{{figure}}

\begin{{table}}[htbp]
\centering
\caption{{Semantic resolution probes across permissive IPv4 parsers.}}
\scriptsize
\begin{{tabular}}{{lllll}}
\toprule
Probe Input & Winsock \texttt{{inet\_aton}} & .NET TryParse & Java 25 ofLiteral & Outcome \\
\midrule
{t3_lines}
\bottomrule
\end{{tabular}}
\end{{table}}

On Layer~B (Table~4, Figure~8), Python \texttt{{IPv4Interface}} accepts {HOST['python_ipv4interface_accepted']}/203 pairs ({HOST['python_ipv4interface_over_accept_vs_classic']} over-accepts vs.\ classic RFC), including wildcard coercion of \texttt{{0.255.255.255}} to \texttt{{/8}}. The broadcast-only defect model yields {HOST['broadcast_only_model_false_accepts_vs_classic']} false accepts, including {HOST['network_id_vectors_accepted_by_broadcast_only_model']} network-ID pairs.

\begin{{table}}[htbp]
\centering
\caption{{Layer B host-assignability acceptance counts ($N=203$).}}
\scriptsize
\begin{{tabular}}{{lccccc}}
\toprule
Category & $n$ & RFC Classic & RFC +/31 & IPv4Interface & IPv4Network* \\
\midrule
{t4_lines}
\midrule
Total & {HOST['total_vectors']} & {HOST['rfc_classic_assignable']} & {HOST['rfc_classic_assignable']+HOST['rfc_modern_p2p_diff_count']} & {HOST['python_ipv4interface_accepted']} & {HOST['python_ipv4network_strict_accepted']} \\
\bottomrule
\end{{tabular}}
\end{{table}}

\begin{{figure}}[htbp]
\centering
\includegraphics[width=0.98\textwidth]{{figures/fig5_host_assignability_breakdown.png}}
\caption{{Acceptance vs.\ rejection counts across the 203-vector host-assignability corpus.}}
\end{{figure}}

\section{{Defect Taxonomy, Threats to Validity, and Conclusion}}
Our four-class taxonomy covers (T1) asymmetric boundary checks, (T2) syntax/semantics conflation, (T3) legacy radix and shorthand drift, and (T4) sentinel and diagnostic opacity. Companion scripts (\texttt{{collect\_os\_interface\_results.ps1}} and \texttt{{.sh}}) enable safe isolated-VM replication on Windows~11 and Linux CLI utilities. Limitations include single-adapter manual GUI observations in Windows~11 and the separation between runtime-library testing and live OS interface mutation. Full scripts and logs are supplied in the companion artifact bundle.

\section*{{References}}
{{\small
\begin{{list}}{{}}{{\setlength{{\leftmargin}}{{2.4em}}\setlength{{\itemindent}}{{-2.4em}}\setlength{{\itemsep}}{{2pt}}}}
{ref_items}
\end{{list}}
}}
\end{{document}}
"""
    output_path.write_text(tex, encoding="utf-8")
    print(f"Saved LaTeX: {output_path}")


if __name__ == "__main__":
    build_docx(ROOT / "JUCS_Manuscript_IPv4_Differential_Testing.docx")
    build_latex(ROOT / "JUCS_Manuscript_IPv4_Differential_Testing.tex")
