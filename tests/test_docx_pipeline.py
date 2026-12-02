import importlib.util
import shutil
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_DIR = REPO_ROOT / "skills" / "_contract_drafting_base"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_fix_docx_tables_transactional_defaults():
    fix_tables = _load_module("fix_docx_tables", BASE_DIR / "fix_docx_tables.py")
    assert fix_tables.USABLE_WIDTH_CM == 16.0
    assert fix_tables.PROFILES[2] == [35, 65]
    for cols, pcts in fix_tables.PROFILES.items():
        assert len(pcts) == cols
        assert sum(pcts) == 100


def test_fix_docx_tables_applies_widths_and_header_heuristics(tmp_path):
    fix_tables = _load_module("fix_docx_tables", BASE_DIR / "fix_docx_tables.py")

    doc = Document()
    multi_row = doc.add_table(rows=2, cols=2)
    multi_row.cell(0, 0).text = "Term"
    multi_row.cell(0, 1).text = "Meaning"
    multi_row.cell(1, 0).text = "Effective Date"
    multi_row.cell(1, 1).text = "Date of execution"

    single_row = doc.add_table(rows=1, cols=2)
    single_row.cell(0, 0).text = "For Party 1"
    single_row.cell(0, 1).text = "For Party 2"

    target_docx = tmp_path / "contract_tables.docx"
    doc.save(str(target_docx))

    loaded = Document(str(target_docx))
    for table in loaded.tables:
        fix_tables.fix_table(table)
    loaded.save(str(target_docx))

    fixed = Document(str(target_docx))
    t_multi, t_single = fixed.tables

    tbl_layout = t_multi._tbl.tblPr.find(qn("w:tblLayout"))
    assert tbl_layout is not None
    assert tbl_layout.get(qn("w:type")) == "fixed"

    tbl_grid = t_multi._tbl.find(qn("w:tblGrid"))
    assert tbl_grid is not None
    grid_widths = [int(col.get(qn("w:w"))) for col in tbl_grid.findall(qn("w:gridCol"))]
    expected_widths = [
        int(16.0 * 35 / 100 * 567),
        int(16.0 * 65 / 100 * 567),
    ]
    assert grid_widths == expected_widths

    hdr_para = t_multi.rows[0].cells[0].paragraphs[0]
    assert hdr_para.alignment == WD_ALIGN_PARAGRAPH.LEFT
    hdr_run = hdr_para.runs[0]
    assert hdr_run.bold is True
    assert hdr_run.font.size == Pt(12)

    single_run = t_single.rows[0].cells[0].paragraphs[0].runs[0]
    assert single_run.bold is not True


def test_build_reference_docx_transactional_styles(tmp_path, monkeypatch):
    build_ref = _load_module("build_reference_docx", BASE_DIR / "build_reference_docx.py")
    out_docx = tmp_path / "reference.docx"
    monkeypatch.setattr(build_ref, "OUT_PATH", out_docx)
    build_ref.main()

    assert out_docx.exists()
    doc = Document(str(out_docx))
    section = doc.sections[0]
    assert round(section.page_width.cm, 1) == 21.0
    assert round(section.page_height.cm, 1) == 29.7
    assert round(section.left_margin.cm, 1) == 2.5
    assert round(section.right_margin.cm, 1) == 2.5
    assert round(section.top_margin.cm, 1) == 2.5
    assert round(section.bottom_margin.cm, 1) == 2.5

    normal = doc.styles["Normal"]
    assert normal.font.name == "Times New Roman"
    assert normal.font.size == Pt(12)
    assert normal.paragraph_format.line_spacing == 1.0

    h1 = doc.styles["Heading 1"]
    assert h1.font.size == Pt(14)
    assert h1.font.bold is True
    assert not h1.font.underline
    assert h1.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.CENTER

    h2 = doc.styles["Heading 2"]
    assert h2.font.size == Pt(12)
    assert h2.font.bold is True
    assert not h2.font.underline
    assert h2.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.LEFT


def test_pair_md_to_docx_script_cli_guards(tmp_path):
    script = BASE_DIR / "pair_md_to_docx.sh"
    assert script.exists()
    content = script.read_text(encoding="utf-8")
    assert "set -euo pipefail" in content
    assert "fix_docx_tables.py" in content

    bash = shutil.which("bash")
    if bash:
        no_args = subprocess.run([bash, str(script)], capture_output=True, text=True)
        assert no_args.returncode == 1

        missing_md = subprocess.run(
            [bash, str(script), str(tmp_path / "does-not-exist.md")],
            capture_output=True,
            text=True,
        )
        assert missing_md.returncode == 2
