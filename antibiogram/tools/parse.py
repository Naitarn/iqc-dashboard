# Parse SCH Antibiogram .xls exports (3 Crystal/N Health layouts) into flat rows.
import xlrd, glob, json, re, sys
FILES = {  # period comes from the file name (in-sheet header dates are unreliable); every file is grouped by half-year
 'Oct-Dec_2024': ('2024', 'H2'),   # only Oct-Dec of H2 2024 was supplied
 'Jan-Mar_2025': ('2025', 'H1'),   # Jan-Mar + Apr-Jun 2025 are summed into H1 2025
 'Apr-Jun_2025': ('2025', 'H1'),
 'Jul-Dec_2025': ('2025', 'H2'),
 'Jan-Jun_2026': ('2026', 'H1'),
 'July-Dec2026': ('2026', 'H2'),
}
SKIP = {'All', 'Unidentified'}  # 'All' repeats the specimen sheets; 'Unidentified' (Jan-Jun 2026) is an exact copy of Blood
SPEC = {'Tissue Fluid': 'Tissue'}
ABX_FIX = {'Cetriaxone': 'Ceftriaxone', 'Benzylpenicilin': 'Benzylpenicillin', 'Fosmycin': 'Fosfomycin'}
ORG_FIX = {  # truncated or spelled-differently names of the same organism
 'Klebsiella pneumoniae ssp pneu': 'Klebsiella pneumoniae ssp pneumoniae',
 'Klebsiella pneumoniae ssp': 'Klebsiella pneumoniae ssp pneumoniae',
 'Salmonella group D (Non Salmonella typhi )': 'Salmonella group D (non-typhi)',
 'Salmonella group D (Non Salmonella typhi)': 'Salmonella group D (non-typhi)',
 'Streptococcus pyogenes': 'Streptococcus pyogenes (Group A)',
 'Streptococcus pyogenes(Streptococcus group A)': 'Streptococcus pyogenes (Group A)',
 'Streptococcus agalactiae(Streptococcus Gr B)': 'Streptococcus agalactiae (Group B)',
 # names cut short by column width in the Jan-Jun 2026 export
 'Streptococcus agalactiae(Strept': 'Streptococcus agalactiae (Group B)',
 'Streptococcus pyogenes(Strept': 'Streptococcus pyogenes (Group A)',
 'Salmonella group D (Non': 'Salmonella group D (non-typhi)',
 'Vibrio parahaemolyticu': 'Vibrio parahaemolyticus',
}
def norm(s):  # names that differ only in spacing are the same name: 'E. coli(ESBL)' = 'E. coli (ESBL)'
    s = re.sub(r'\s*\(\s*', ' (', s.strip()); s = re.sub(r'\s*\)', ')', s)
    return re.sub(r'\s+', ' ', s)
ORG_FIX = {norm(k): v for k, v in ORG_FIX.items()}
isnum = lambda v: isinstance(v, str) and re.match(r'^\s*\d+\s*$', v)
rows = []; meta = []
for f in sorted(glob.glob(sys.argv[1] + '/*.xls')):
    key = next(k for k in FILES if k in f)
    year, code = FILES[key]
    wb = xlrd.open_workbook(f)
    for s in wb.sheets():
        if s.name in SKIP: continue
        spec = SPEC.get(s.name, s.name)
        R = [s.row_values(r) for r in range(s.nrows)]
        # isolates column = the column holding a bare integer string in data rows
        first = next(r for r in range(s.nrows) if any(isnum(v) for v in R[r][:8]))
        isocol = next(c for c, v in enumerate(R[first][:8]) if isnum(v))
        hdr = max((r for r in range(first) if sum(isinstance(v, str) and v.strip() != '' for v in R[r][isocol+1:]) >= 2))
        names = {c: ABX_FIX.get(v.strip(), v.strip()) for c, v in enumerate(R[hdr]) if c > isocol and isinstance(v, str) and v.strip() and v.strip() != 'No. of Isolation'}
        seen = {}
        r = first; n_org = 0
        while r < s.nrows - 1:
            a = R[r]
            if isnum(a[isocol]):
                b = R[r+1]
                left = [v for v in a[:isocol] if isinstance(v, str) and v.strip()]
                raw = left[0] if left else b[0]
                name = norm(raw)
                org = ORG_FIX.get(name, name)
                # rows the file lists separately stay separate, except names that differ only in spacing
                # (those are merged). If a spelling fix would merge two rows of one sheet, keep the file's name.
                if org in seen and seen[org] != name:
                    org = name
                seen.setdefault(org, name)
                n_org += 1
                for c, ab in names.items():
                    p = a[c] if c < len(a) else ''
                    n = b[c] if c < len(b) else ''
                    if isinstance(n, float) and n > 0:
                        p = float(p) if p != '' else 0.0
                        rows.append(dict(y=year, p=code, s=spec, o=org, a=ab, pct=round(p, 2), n=int(n), S=int(round(p * n / 100))))
                rows.append(dict(y=year, p=code, s=spec, o=org, a='__ISO__', n=int(a[isocol])))
                r += 2
            else:
                r += 1
        meta.append((key, s.name, spec, n_org, len(names)))
for m in meta: print(m)
# merge rows that now share a name (sum tested, susceptible and isolates)
agg = {}
for r in rows:
    k = (r['y'], r['p'], r['s'], r['o'], r['a'])
    if k in agg:
        agg[k]['n'] += r['n']
        if 'S' in r: agg[k]['S'] += r['S']
    else:
        agg[k] = dict(r)
rows = list(agg.values())
for r in rows:
    if 'S' in r: r['pct'] = round(100 * r['S'] / r['n'], 2)
json.dump(rows, open(sys.argv[2], 'w'), ensure_ascii=False)
print(len(rows))
