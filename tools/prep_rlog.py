"""WIR Log and MIR Log: the user's standard workbooks ("07. Project Logs", 16 Nov 2026) prepared as the templates the Library fills.
Nothing of the format changes. Only: the calculation chain is left out (Excel rebuilds it; rows are added to the logs),
the workbook is set to recalculate when opened, and the note of the folder it was last saved in is removed.
Usage: python3 tools/prep_rlog.py <WIR Log - Standard.xlsx> <MIR Log - Standard.xlsx> <NCR Log - Standard.xlsx> <SOR Log - Standard.xlsx>
Writes build/rlog/wir.xlsx, mir.xlsx, ncr.xlsx and sor.xlsx. These are also the standard files kept in the user's
"07. Project Logs" folder: when the application's format changes, the old standard goes to "Previous Formats" there."""
import sys, os, re, zipfile
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ---- MIR Log without Level and Delivery / Storage Location (user, 21 Nov 2026: "remove the column E and F in MIR form as those
# are not applicable in MIR"): columns E and F are taken out of the seven logs and the Transmittal Sheet, and every cell,
# formula, merge, list, colour rule, print area and picture to the right moves two columns left, as Excel does on Delete.
SHIFT = {'MEC', 'PLU', 'ELE', 'ELV', 'FF', 'LPG', 'MEP', 'Transmittal Sheet'}
def c2n(c):
    n = 0
    for ch in c: n = n * 26 + ord(ch) - 64
    return n
def n2c(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s
def mapcol(c, end=False):
    """a column letter after the deletion; inside the deleted pair a range start goes to the next column and a range end to the one before"""
    n = c2n(c)
    if n in (5, 6): return n2c(4 if end else 5), True
    return n2c(n - 2 if n > 6 else n), False
REF = re.compile(r"(?<![A-Za-z0-9_.$'])(\$?)([A-Z]{1,2})(\$?)(\d+)(?::(\$?)([A-Z]{1,2})(\$?)(\d+))?(?![A-Za-z0-9_(!])|(?<![A-Za-z0-9_.$'])(\$?)([A-Z]{1,2}):(\$?)([A-Z]{1,2})(?![A-Za-z0-9_(!$])")
QUAL = re.compile(r"((?:'[^']+'|[A-Za-z_][A-Za-z0-9_]*)!)")
def shift_refs(text, own, soft=False):
    """moves the references of a formula (or a list of ranges) that point at a sheet that lost the columns"""
    out = []
    for qi, part in enumerate(re.split(r'("(?:[^"]|"")*")', text)):          # not inside quoted text
        if qi % 2: out.append(part); continue
        bits = QUAL.split(part); res = []
        def f(m):
            if m.group(2):
                a, da = mapcol(m.group(2)); t = m.group(1) + a + m.group(3) + m.group(4)
                if m.group(6):
                    b, db = mapcol(m.group(6), True); assert c2n(b) >= c2n(a), text[:200]
                    t += ':' + m.group(5) + b + m.group(7) + m.group(8)
                else: assert soft or not da, ('reference to a removed column', text[:200])
                return t
            a, da = mapcol(m.group(10)); b, db = mapcol(m.group(12), True); assert c2n(b) >= c2n(a), text[:200]
            return m.group(9) + a + ':' + m.group(11) + b
        for bi, bit in enumerate(bits):
            if bi % 2: res.append(bit); continue
            if bi == 0:
                if own: bit = REF.sub(f, bit)
            else:
                # a sheet name covers only the reference right after it; the rest of the text is the formula's own sheet again
                q = bits[bi - 1][:-1].strip("'") in SHIFT; m = REF.match(bit)
                first, rest = (bit[:m.end()], bit[m.end():]) if m else ('', bit)
                if q and first: first = REF.sub(f, first)
                if own: rest = REF.sub(f, rest)
                bit = first + rest
            res.append(bit)
        out.append(''.join(res))
    return ''.join(out)
def drop_cols_sheet(t):
    """a log sheet or the Transmittal Sheet: cells of E and F out, the rest two columns left"""
    def cell(m):
        col, row = m.group(2), m.group(3); n = c2n(col)
        if n in (5, 6): return ''
        return m.group(1) + n2c(n - 2 if n > 6 else n) + row + m.group(4)
    a = t.index('<sheetData>'); b = t.index('</sheetData>')
    body = re.sub(r'(<c r=")([A-Z]+)(\d+)("[^>]*?(?:/>|>.*?</c>))', cell, t[a:b], flags=re.S)
    body = body.replace(' spans="1:14"', ' spans="1:12"')
    body = re.sub(r'(<f[^>]*?) ref="([^"]+)"', lambda m: m.group(1) + ' ref="' + shift_refs(m.group(2), True) + '"', body)
    body = re.sub(r'(<f[^>]*>)([^<]+)(</f>)', lambda m: m.group(1) + shift_refs(m.group(2), True) + m.group(3), body)
    head, tail = t[:a], t[b:]
    head = re.sub(r'<cols>.*?</cols>', '<cols><col min="1" max="1" width="5.7109375" customWidth="1"/><col min="2" max="2" width="12.7109375" customWidth="1"/>'
                  '<col min="3" max="3" width="28.7109375" customWidth="1"/><col min="4" max="4" width="10.7109375" customWidth="1"/><col min="5" max="5" width="70.7109375" customWidth="1"/>'
                  '<col min="6" max="11" width="15.7109375" customWidth="1"/><col min="12" max="12" width="34.28515625" customWidth="1"/><col min="13" max="13" width="13.7109375" customWidth="1"/>'
                  '<col min="14" max="14" width="9.140625" customWidth="1"/><col min="15" max="15" width="68.5703125" hidden="1" customWidth="1" outlineLevel="1" collapsed="1"/>'
                  '<col min="16" max="16" width="9.140625" customWidth="1" collapsed="1"/></cols>', head, flags=re.S)
    fix = lambda m: m.group(1) + ' '.join(shift_refs(x, True) for x in m.group(2).split(' ')) + '"'
    head = re.sub(r'((?:dimension ref|topLeftCell|activeCell|sqref)=")([^"]+)"', lambda m: m.group(1) + ' '.join(shift_refs(x, True, True) for x in m.group(2).split(' ')) + '"', head)
    merges = []
    def merge(m):
        r = shift_refs(m.group(1), True); a1, b1 = (r.split(':') + [None])[:2]
        return '' if b1 is None or a1 == b1 else '<mergeCell ref="%s"/>' % r
    tail = re.sub(r'<mergeCell ref="([^"]+)"/>', merge, tail)
    tail = re.sub(r'<mergeCells count="\d+">', lambda m: '<mergeCells count="%d">' % tail.count('<mergeCell ref='), tail)
    tail = re.sub(r'((?:autoFilter ref|sqref)=")([^"]+)"', fix, tail)
    tail = re.sub(r'(<formula>)([^<]+)(</formula>)', lambda m: m.group(1) + shift_refs(m.group(2), True) + m.group(3), tail)
    return head + body + tail
def drop_cols(name, d):
    if re.fullmatch(r'xl/worksheets/sheet[2-9]\.xml', name): return drop_cols_sheet(d.decode()).encode()
    if name in ('xl/worksheets/sheet1.xml', 'xl/worksheets/sheet11.xml'):                # Summary and the helper sheet: their formulas point at the logs
        return re.sub(r'(<f[^>]*>)([^<]+)(</f>)', lambda m: m.group(1) + shift_refs(m.group(2), False) + m.group(3), d.decode()).encode()
    if name == 'xl/workbook.xml':
        return re.sub(r'(<definedName [^>]*>)([^<]+)(</definedName>)', lambda m: m.group(1) + shift_refs(m.group(2), False) + m.group(3), d.decode()).encode()
    if re.fullmatch(r'xl/drawings/drawing[2-9]\.xml', name):
        return re.sub(r'<xdr:col>(\d+)</xdr:col>', lambda m: '<xdr:col>%d</xdr:col>' % (int(m.group(1)) - 2 if int(m.group(1)) >= 6 else int(m.group(1))), d.decode()).encode()
    return d
# ---- WIR and MIR: the revision column is headed "Rev. No." (user, 21 Nov 2026); the standards of 25 Nov 2026 have "Returned Date" themselves
def rev_no(name, d):
    if not re.fullmatch(r'xl/worksheets/sheet[2-9]\.xml', name): return d
    t = d.decode(); t2, n = re.subn(r'<c r="D11" s="(\d+)" t="s"><v>\d+</v></c>', r'<c r="D11" s="\1" t="inlineStr"><is><t>Rev. No.</t></is></c>', t, count=1)
    assert n == 1, name
    return t2.encode()

# ---- NCR and SOR (user, 25 Nov 2026): the standards came with a sample project (names, logos' labels, sample rows). The application's
# copy is neutral: "PROJECT NAME HERE", ": XXX", empty log rows (numbers, discipline and formulas kept), no remembered sample values.
def neutral_nc(files, kind):
    sheets = sorted(n for n in files if re.fullmatch(r'xl/worksheets/sheet\d+\.xml', n))
    T = {n: files[n].decode() for n in sheets}
    ss = files['xl/sharedStrings.xml'].decode(); sis = re.findall(r'<si>.*?</si>', ss, flags=re.S)
    def sidx(sheet, ref):
        m = re.search(r'<c r="%s" s="\d+" t="s"><v>(\d+)</v></c>' % ref, T[sheet]); assert m, (sheet, ref); return int(m.group(1))
    s2 = 'xl/worksheets/sheet2.xml'
    sis[sidx(s2, 'A1')] = '<si><t>PROJECT NAME HERE</t></si>'
    sis[sidx('xl/worksheets/sheet1.xml', 'A1')] = '<si><t xml:space="preserve">PROJECT : </t></si>'
    for r in (2, 3, 4, 5): sis[sidx(s2, 'C%d' % r)] = '<si><t>: XXX</t></si>'
    def blank_formula(m):
        attrs = re.sub(r' t="\w+"', '', m.group(1)); return '<c %s t="str">%s<v></v></c>' % (attrs.strip(), m.group(2))
    FCELL = r'<c ([^>]*)>(<f[^>]*>[^<]*</f>|<f[^>]*/>)(?:<v>[^<]*</v>|<v/>)?</c>'
    for n in sheets:
        k = int(re.search(r'sheet(\d+)', n).group(1)); t = T[n]
        if 2 <= k <= 10:
            a = t.index('<row r="11"'); b = t.index('</sheetData>'); body = t[a:b]
            if k <= 9:
                def cell(m):
                    col = m.group(1)
                    if m.group(0).find('<f') >= 0 or col in ('A', 'B'): return m.group(0)
                    return '<c r="%s%s" s="%s"/>' % (col, m.group(2), m.group(3))
                body = re.sub(r'<c r="([A-Z]+)(\d+)" s="(\d+)"[^>]*?(?:/>|>.*?</c>)', cell, body, flags=re.S)
            body = re.sub(FCELL, blank_formula, body)
            t = t[:a] + body + t[b:]
            for col in 'JKLMN':                         # the counters start at nothing logged
                t, c = re.subn(r'(<c r="%s9"[^>]*>(?:<f[^>]*>[^<]*</f>))<v>[^<]*</v>' % col, r'\g<1><v>0</v>', t); assert c == 1, (n, col)
            # the standard's own leftovers, put right (25 Nov 2026): the colours and the status list cover every row (SOR had a gap at
            # rows 211 to 310), a status list of the MIR workbook left on the date columns J and K from row 61 is taken out (NCR), and
            # the note on the date cell names this log
            t = t.replace('sqref="L11:M210 L311:M9999"', 'sqref="L11:M9999"')
            if k <= 9:
                t, c = re.subn(r'(<dataValidation type="list"[^>]*sqref="L11:M)\d+"', lambda m: m.group(1) + str(int(re.findall(r'<row r="(\d+)"', t)[-1])) + '"', t); assert c == 1, n
                t, c = re.subn(r'<dataValidation type="list"[^>]*sqref="J61:K232"[^>]*>.*?</dataValidation>', '', t, flags=re.S)
                if c: t = re.sub(r'(<dataValidations[^>]*count=")(\d+)"', lambda m: m.group(1) + str(int(m.group(2)) - c) + '"', t)
            t = t.replace('to list the MIRs of that day.', 'to list the %ss of that day.' % kind.upper())
        if k == 1:                                     # the Summary starts at nothing logged
            for r in range(6, 15):
                for col in 'CDEFGHIJ': t, c = re.subn(r'(<c r="%s%d"[^>]*>(?:<f[^>]*>[^<]*</f>|<f[^>]*/>))<v>[^<]*</v>' % (col, r), r'\g<1><v>0</v>', t); assert c == 1, (col, r)
        T[n] = t; files[n] = t.encode()
    used = set(int(x) for t in T.values() for x in re.findall(r't="s"><v>(\d+)</v>', t))
    sis = [x if i in used else '<si><t></t></si>' for i, x in enumerate(sis)]
    a = ss.index('<si>'); b = ss.rindex('</si>') + 5
    files['xl/sharedStrings.xml'] = (ss[:a] + ''.join(sis) + ss[b:]).encode()
    # every log sheet prints its columns A to N (the print areas of some sheets stopped at L)
    w = files['xl/workbook.xml'].decode()
    w, c = re.subn(r'(<definedName name="_xlnm\.Print_Area" localSheetId="[1-8]">[A-Z]+!\$A\$1:\$)[A-Z]+(\$\d+)', r'\g<1>N\g<2>', w); assert c == 8, c
    files['xl/workbook.xml'] = w.encode()
    return files

# ---- MIR (user's sample "02. Templates/Template - MIR Log/MIR Log - Template.xlsx", 10 Dec 2026): columns A to M with LPO/PO No. and
# Delivery Note No. in place of the Planned Submission Date, a block of four rows, a box of its own for each of Client, Consultant,
# Main Contractor and Subcontractor, STATUS / TOTAL in front of the counters, 200 rows ready. The sample carries the CBD Phase 2
# project; the application's copy is neutral, and three things the sample picked up while being made are tidied:
# every log opens at its first row (some were left scrolled down), each logo is there once (six sheets had every logo twice,
# one on top of the other), and the leftover formats of rows 212 to 1283 in columns F and G are left out.
def neutral_mir(files):
    sheets = sorted(n for n in files if re.fullmatch(r'xl/worksheets/sheet\d+\.xml', n))
    T = {n: files[n].decode() for n in sheets}
    ss = files['xl/sharedStrings.xml'].decode(); sis = re.findall(r'<si>.*?</si>', ss, flags=re.S)
    def sidx(sheet, ref):
        m = re.search(r'<c r="%s" s="\d+" t="s"><v>(\d+)</v></c>' % ref, T[sheet]); assert m, (sheet, ref); return int(m.group(1))
    logs = ['xl/worksheets/sheet%d.xml' % k for k in range(2, 10)]            # seven logs and the Transmittal Sheet
    bar = {sidx(n, 'A1') for n in logs}; assert len(bar) == 1, bar
    sis[bar.pop()] = '<si><t>PROJECT NAME HERE</t></si>'
    sis[sidx('xl/worksheets/sheet1.xml', 'A1')] = '<si><t xml:space="preserve">PROJECT : </t></si>'
    for r in (2, 3, 4):
        ix = {sidx(n, 'C%d' % r) for n in logs}; assert len(ix) == 1, (r, ix); sis[ix.pop()] = '<si><t>: XXX</t></si>'
    assert all(re.sub('<[^>]+>', '', sis[sidx(n, 'C5')]).startswith(': OXYPRO') for n in logs)
    def blank_formula(m):
        attrs = re.sub(r' t="\w+"', '', m.group(1)); return '<c %s t="str">%s<v></v></c>' % (attrs.strip(), m.group(2))
    FCELL = r'<c ([^>]*)>(<f[^>]*>[^<]*</f>|<f[^>]*/>)(?:<v>[^<]*</v>|<v/>)?</c>'
    for n in logs:
        k = int(re.search(r'sheet(\d+)', n).group(1)); t = T[n]
        a = t.index('<row r="12"'); b = t.index('</sheetData>'); body = t[a:b]
        if k <= 8:
            c = body.find('<row r="212"')
            if c >= 0: body = body[:c]
            assert len(re.findall(r'<row r="\d+"', body)) == 200, n
            def cell(m):
                col = m.group(1)
                if m.group(0).find('<f') >= 0 or col in ('A', 'B'): return m.group(0)
                return '<c r="%s%s" s="%s"/>' % (col, m.group(2), m.group(3))
            body = re.sub(r'<c r="([A-Z]+)(\d+)" s="(\d+)"[^>]*?(?:/>|>.*?</c>)', cell, body, flags=re.S)
        body = re.sub(FCELL, blank_formula, body)
        t = t[:a] + body + t[b:]
        if k <= 8: t = re.sub(r'<dimension ref="[^"]+"/>', '<dimension ref="A1:M211"/>', t, count=1)
        for col in 'GHIJKLM':
            t, c = re.subn(r'(<c r="%s10"[^>]*>(?:<f[^>]*>[^<]*</f>))<v>[^<]*</v>' % col, r'\g<1><v>0</v>', t); assert c == 1, (n, col)
        t, c = re.subn(r'<sheetViews>.*?</sheetViews>', lambda m: re.sub(r'(topLeftCell|activeCell|sqref)="[A-Z]+\d+(?::[A-Z]+\d+)?"', lambda q: q.group(1) + '="A12"', m.group(0)), t, flags=re.S); assert c == 1
        T[n] = t; files[n] = t.encode()
    t = T['xl/worksheets/sheet1.xml']
    for r in range(6, 14):
        for col in 'CDEFGHIJ': t, c = re.subn(r'(<c r="%s%d"[^>]*>(?:<f[^>]*>[^<]*</f>|<f[^>]*/>))<v>[^<]*</v>' % (col, r), r'\g<1><v>0</v>', t); assert c == 1, (col, r)
    T['xl/worksheets/sheet1.xml'] = t; files['xl/worksheets/sheet1.xml'] = t.encode()
    used = set(int(x) for t in T.values() for x in re.findall(r't="s"><v>(\d+)</v>', t))
    sis = [x if i in used else '<si><t></t></si>' for i, x in enumerate(sis)]
    a = ss.index('<si>'); b = ss.rindex('</si>') + 5
    files['xl/sharedStrings.xml'] = (ss[:a] + ''.join(sis) + ss[b:]).encode()
    for k in range(2, 10):                                                     # each logo once
        n = 'xl/drawings/drawing%d.xml' % k; d = files[n].decode(); seen = set()
        def one(m):
            e = re.search(r'r:embed="([^"]+)"', m.group(0)).group(1)
            if e in seen: return ''
            seen.add(e); return m.group(0)
        d = re.sub(r'<xdr:oneCellAnchor>.*?</xdr:oneCellAnchor>', one, d, flags=re.S); assert len(seen) == 4, (n, seen)
        files[n] = d.encode()
    return files

# ---- WIR, NCR and SOR (user, 10 Dec 2026: "only Client, Consultant, Main Contractor and Subcontractor ... the MEP Consultant details
# to be omitted"): the block has four rows as in the MIR sample. MAIN CONTRACTOR and MEP CONTRACTOR move up one row; row 6 stays, empty.
def block4(files, last):
    for k in range(2, last + 1):
        n = 'xl/worksheets/sheet%d.xml' % k; t = files[n].decode()
        def get(ref):
            m = re.search(r'<c r="%s" s="(\d+)" t="s"><v>(\d+)</v></c>' % ref, t); assert m, (n, ref); return m
        a5, a6, c6 = get('A5').group(2), get('A6').group(2), get('C6').group(2)
        def put(ref, v):
            nonlocal t
            m = get(ref); t = t[:m.start()] + ('<c r="%s" s="%s" t="s"><v>%s</v></c>' % (ref, m.group(1), v) if v is not None else '<c r="%s" s="%s"/>' % (ref, m.group(1))) + t[m.end():]
        put('A4', a5); put('A5', a6); put('A6', None); put('C5', c6); put('C6', None)
        files[n] = t.encode()
    return files

# ---- NCR and SOR legends (user's picture, 11 Dec 2026): the same four meanings in both workbooks, without the log's name
NC_LEGEND = {3: 'OPEN - CORRECTIVE ACTION PENDING', 4: 'CLOSED', 5: 'REVISE &amp; RESUBMIT', 6: 'UNDER REVIEW BY CONSULTANT'}
def legend_nc(files):
    # written into the cells M3:M6 of the logs and the Transmittal Sheet as their own text (the SOR Transmittal Sheet shared its
    # words with other cells)
    for k in range(2, 11):
        n = 'xl/worksheets/sheet%d.xml' % k; t = files[n].decode()
        for r, text in NC_LEGEND.items():
            t, c = re.subn(r'<c r="M%d" s="(\d+)" t="s"><v>\d+</v></c>' % r, lambda m: '<c r="M%d" s="%s" t="inlineStr"><is><t>%s</t></is></c>' % (r, m.group(1), text), t); assert c == 1, (n, r)
        files[n] = t.encode()
    return files

def received_nc(files):
    # 11 Dec 2026: the Summary heading and its note say "Total Received", not "Total Raised"
    ss = files['xl/sharedStrings.xml'].decode(); assert ss.count('Total Raised') == 2
    files['xl/sharedStrings.xml'] = ss.replace('Total Raised', 'Total Received').encode()
    return files

def prep(src, kind):
    zin = zipfile.ZipFile(src); out = os.path.join(here, 'build', 'rlog', kind + '.xlsx')
    files = {it.filename: zin.read(it.filename) for it in zin.infolist() if it.filename != 'xl/calcChain.xml'}
    order = [it.filename for it in zin.infolist() if it.filename != 'xl/calcChain.xml']
    t = files['[Content_Types].xml'].decode(); n = len(t); t = re.sub(r'<Override PartName="/xl/calcChain.xml"[^>]*/>', '', t); assert len(t) < n; files['[Content_Types].xml'] = t.encode()
    t = files['xl/_rels/workbook.xml.rels'].decode(); n = len(t); t = re.sub(r'<Relationship [^>]*calcChain[^>]*/>', '', t); assert len(t) < n; files['xl/_rels/workbook.xml.rels'] = t.encode()
    t = files['xl/workbook.xml'].decode()
    t, a = re.subn(r'<mc:AlternateContent[^>]*>.*?</mc:AlternateContent>', '', t, flags=re.S); assert a <= 1
    t, b = re.subn(r'<calcPr calcId="(\d+)"([^>]*)/>', lambda m: '<calcPr calcId="%s"%s fullCalcOnLoad="1"/>' % (m.group(1), m.group(2).replace(' fullCalcOnLoad="1"', '')), t); assert b == 1
    files['xl/workbook.xml'] = t.encode()
    if kind == 'wir':
        for n in order: files[n] = rev_no(n, files[n])
    # MIR until 10 Dec 2026: rev_no and drop_cols (columns E and F out of the old standard). The sample of 10 Dec has its own columns.
    if kind == 'mir': files = neutral_mir(files)
    if kind in ('ncr', 'sor'): files = neutral_nc(files, kind)
    if kind == 'wir': files = block4(files, 9)
    if kind in ('ncr', 'sor'): files = block4(files, 10)
    if kind in ('ncr', 'sor'): files = legend_nc(files)
    if kind in ('ncr', 'sor'): files = received_nc(files)
    zout = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9)
    for n in order:
        zi = zipfile.ZipInfo(n, date_time=(2026, 12, 11, 0, 0, 0) if kind in ('ncr', 'sor') else (2026, 12, 10, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
        zout.writestr(zi, files[n], compresslevel=9)
    zout.close(); print(out, os.path.getsize(out) // 1024, 'KB')
for k, f in zip(['wir', 'mir', 'ncr', 'sor'], sys.argv[1:5]):
    if f != '-': prep(f, k)          # '-' leaves that template as it is
