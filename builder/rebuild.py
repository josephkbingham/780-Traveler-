"""Rebuild PC00780_Build_Guide.html after adding Oracle BOM exports or editing the mod catalog.

Usage (from this folder):
    python rebuild.py "D:\\Downloads\\PCBA_Review\\PCBA_Review"

Needs: Python 3.10+, pip install openpyxl pandas lxml numpy scipy
Reads from the PCBA_Review folder:
    oracle_refdes_boms.json, Oracle BOM\\*.xls and Oracle BOM\\New folder\\*.xls,
    pc00780_mod_catalog.json, PC00780_Mod_Structure.xlsx, wi_part_changes.json, wi_docs_by_bom.xlsx
Board model (only when the STEP changes):
    python scripts/step_xcaf.py <board.step> work/mesh_b.npz work/names_b.json
    python scripts/pack3d_b.py work/mesh_b.npz work/names_b.json assets/board_b.b64 assets/board_b_meta.json
    python scripts/render_parts2d.py   (then copy work/parts2d.json to assets/)
Writes: ..\\PC00780_Build_Guide.html, ..\\pc00780_build_steps.json and ..\\ISSUES.md
"""
import sys, os, json, shutil, subprocess

here = os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
src = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(here, '..', '..'))
py = sys.executable
os.makedirs('work', exist_ok=True)
for f in os.listdir('assets'):
    shutil.copy(os.path.join('assets', f), os.path.join('work', f))

def run(*a):
    print('>', ' '.join(a)); subprocess.check_call([py, *a])

# 1. merge every Oracle ref-des export into one BOM file
merged = os.path.join(src, 'oracle_refdes_boms.json')
run('scripts/parse_oracle.py', merged, os.path.join(src, 'Oracle BOM'), 'work/oracle_all.json')
run('scripts/parse_oracle.py', 'work/oracle_all.json', os.path.join(src, 'Oracle BOM', 'New folder'), 'work/oracle_all.json')
# 2. steps per SKU
run('scripts/build_data.py', src, 'work/steps.json', 'work/ipc_refs.json', 'work/oracle_all.json', 'work/board_b_meta.json')
# 4. check every BOM line landed in a step with the right qty
run('scripts/verify.py')
# 5. single-file app
out = os.path.abspath(os.path.join(here, '..', 'PC00780_Build_Guide.html'))
run('scripts/build_html.py', out)
shutil.copy('work/steps.json', os.path.join(here, '..', 'pc00780_build_steps.json'))
# 6. engineering issue list
run('scripts/gen_issues.py', 'work/steps.json', os.path.join(here, '..', 'ISSUES.md'))
print('Done:', out)
