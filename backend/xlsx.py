"""Small, dependency-free reader/writer for basic inventory .xlsx workbooks."""
import json
import sys
import zipfile
import xml.etree.ElementTree as ET
from io import BytesIO

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'rel': 'http://schemas.openxmlformats.org/package/2006/relationships'}

def read_book(raw):
    with zipfile.ZipFile(BytesIO(raw)) as z:
        workbook = ET.fromstring(z.read('xl/workbook.xml'))
        rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        targets = {r.attrib['Id']: r.attrib['Target'] for r in rels}
        sheet = workbook.find('m:sheets/m:sheet', NS)
        if sheet is None:
            raise ValueError('Workbook has no worksheets')
        target = targets[sheet.attrib['{'+NS['r']+'}id']].lstrip('/')
        sheet_path = target if target.startswith('xl/') else 'xl/' + target
        shared = []
        if 'xl/sharedStrings.xml' in z.namelist():
            root = ET.fromstring(z.read('xl/sharedStrings.xml'))
            shared = [''.join(t.text or '' for t in si.findall('.//m:t', NS)) for si in root.findall('m:si', NS)]
        root = ET.fromstring(z.read(sheet_path))
        result = []
        for row in root.findall('.//m:sheetData/m:row', NS):
            cells = []
            for cell in row.findall('m:c', NS):
                ref = cell.attrib.get('r', 'A1')
                col = 0
                for ch in ''.join(c for c in ref if c.isalpha()):
                    col = col * 26 + ord(ch.upper()) - 64
                col -= 1
                while len(cells) <= col:
                    cells.append('')
                value = cell.find('m:v', NS)
                inline = cell.find('m:is', NS)
                rawval = value.text if value is not None else ''
                if cell.attrib.get('t') == 's' and rawval:
                    rawval = shared[int(rawval)]
                elif cell.attrib.get('t') == 'inlineStr' and inline is not None:
                    rawval = ''.join(t.text or '' for t in inline.findall('.//m:t', NS))
                cells[col] = rawval
            result.append(cells)
        return result

def write_book(rows):
    main = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    ET.register_namespace('', main)
    workbook = ET.Element('{%s}workbook' % main, {'xmlns:r': NS['r']})
    sheets = ET.SubElement(workbook, '{%s}sheets' % main)
    ET.SubElement(sheets, '{%s}sheet' % main, {'name': 'Inventory', 'sheetId': '1', '{%s}id' % NS['r']: 'rId1'})
    relationships = ET.Element('{%s}Relationships' % NS['rel'])
    ET.SubElement(relationships, '{%s}Relationship' % NS['rel'], {'Id':'rId1','Type':'http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet','Target':'worksheets/sheet1.xml'})
    ET.SubElement(relationships, '{%s}Relationship' % NS['rel'], {'Id':'rId2','Type':'http://schemas.openxmlformats.org/officeDocument/2006/officeDocument','Target':'workbook.xml'})
    content = ET.Element('Types', {'xmlns':'http://schemas.openxmlformats.org/package/2006/content-types'})
    ET.SubElement(content,'Default',{'Extension':'rels','ContentType':'application/vnd.openxmlformats-package.relationships+xml'})
    ET.SubElement(content,'Default',{'Extension':'xml','ContentType':'application/xml'})
    ET.SubElement(content,'Override',{'PartName':'/xl/workbook.xml','ContentType':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml'})
    ET.SubElement(content,'Override',{'PartName':'/xl/worksheets/sheet1.xml','ContentType':'application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml'})
    sheet = ET.Element('{%s}worksheet' % main)
    data = ET.SubElement(sheet, '{%s}sheetData' % main)
    for ri, row in enumerate(rows, 1):
        xrow = ET.SubElement(data, '{%s}row' % main, {'r':str(ri)})
        for ci, value in enumerate(row):
            n, col = ci + 1, ''
            while n:
                n, rem = divmod(n - 1, 26)
                col = chr(65 + rem) + col
            ref = f'{col}{ri}'
            cell = ET.SubElement(xrow, '{%s}c' % main, {'r':ref})
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                ET.SubElement(cell, '{%s}v' % main).text = str(value)
            else:
                cell.set('t','inlineStr')
                inline = ET.SubElement(cell, '{%s}is' % main)
                ET.SubElement(inline, '{%s}t' % main).text = str(value if value is not None else '')
    out = BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ET.tostring(content, encoding='utf-8', xml_declaration=True))
        z.writestr('_rels/.rels', b'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/workbook.xml', ET.tostring(workbook, encoding='utf-8', xml_declaration=True))
        z.writestr('xl/_rels/workbook.xml.rels', ET.tostring(relationships, encoding='utf-8', xml_declaration=True))
        z.writestr('xl/worksheets/sheet1.xml', ET.tostring(sheet, encoding='utf-8', xml_declaration=True))
    return out.getvalue()

def main():
    mode = sys.argv[1]
    payload = sys.stdin.buffer.read()
    if mode == 'import':
        rows = read_book(payload)
        if rows:
            print(json.dumps(rows, ensure_ascii=False))
    elif mode == 'export':
        rows = json.loads(payload.decode('utf-8'))
        sys.stdout.buffer.write(write_book(rows))
    else:
        raise ValueError('Unknown mode')

if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
