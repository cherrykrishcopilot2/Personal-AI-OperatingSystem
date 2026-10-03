"""Prepare the user-selected batch for preview. No canonical writes or ingestion apply."""
import argparse
import hashlib
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zipfile

import harness as h

LIBRARY = Path(r'C:\Users\chara\Documents\My Library(organised by codex)\DevOps\Projects\KnackForge\Elastic Runners')
NAMES = ['1)Kubernetes+helm(1).txt', 'BRD-implimentation-explaination.txt',
         'Elastic_Runner_Solution_Design_BRD_v1 1 (1).docx', 'Terragrunt setup intial.txt']
EVIDENCE = h.ROOT / 'Audit-documentation/evidence/real-elastic-preview'
INBOX = h.ROOT / 'inbox/elastic-runners/real-batch-2026-10-03'
NS = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}


def scan(text):
    matches = []
    for index, pattern in enumerate(h.SECRET_PATTERNS):
        for match in re.finditer(pattern, text):
            matches.append({'pattern':index, 'line':text.count('\n', 0, match.start()) + 1})
    return matches


def preserve(path, content):
    h.require(not path.exists() or path.read_bytes() == content, 'Intake destination differs; refusing overwrite')
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def extract(data_path):
    paragraphs, metadata = [], {}
    with zipfile.ZipFile(data_path) as package:
        names = package.namelist()
        xml = ET.fromstring(package.read('word/document.xml'))
        for i, paragraph in enumerate(xml.findall('.//w:p', NS), 1):
            text = ''.join(node.text or '' for node in paragraph.findall('.//w:t', NS))
            if text.strip():
                paragraphs.append((i, text))
        metadata = {'paragraphs':len(paragraphs), 'tables':len(xml.findall('.//w:tbl', NS)),
                    'images':len([n for n in names if n.startswith('word/media/') and not n.endswith('/')]),
                    'tracked_insertions':len(xml.findall('.//w:ins', NS)),
                    'tracked_deletions':len(xml.findall('.//w:del', NS)),
                    'comments_present':'word/comments.xml' in names}
        extra = []
        for name in names:
            if name.endswith('.xml') and name.startswith(('word/', 'docProps/')):
                try:
                    extra.append(' '.join(ET.fromstring(package.read(name)).itertext()))
                except ET.ParseError:
                    metadata['unparsed_xml_part'] = True
        metadata['xml_secret_findings'] = scan('\n'.join(extra))
    body = '\n'.join(f'[paragraph {i}] {text}' for i, text in paragraphs) + '\n'
    return body, metadata


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    INBOX.mkdir(parents=True, exist_ok=True)
    inventory = []
    for name in NAMES:
        source = LIBRARY / name
        data = source.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        item = {'original_path':str(source), 'filename':name, 'bytes':len(data), 'sha256':sha,
                'inbox_path':(INBOX / name).relative_to(h.ROOT).as_posix(),
                'authorship_date':'unknown; filesystem timestamp is not source authorship evidence'}
        if source.suffix == '.txt':
            text = data.decode('utf-8-sig')
            findings = scan(text)
            item.update(text_lines=len(text.splitlines()), secret_findings=findings,
                        preflight_status='blocked-potential-secret' if findings else 'safe-text')
        else:
            body, extraction = extract(source)
            item.update(preflight_status='binary-blocked-by-V2', extraction=extraction)
            if not extraction['xml_secret_findings'] and not scan(body):
                derivative_name = name + '.extracted.txt'
                derivative = ('DERIVED TEXT FOR REVIEW ONLY\nOriginal filename: ' + name +
                              '\nOriginal SHA256: ' + sha +
                              '\nExtraction: OOXML paragraph/table text in document order; images and layout are not interpreted.\n'
                              'Authorship date and approval status are unverified.\n\n' + body)
                preserve(INBOX / derivative_name, derivative.encode('utf-8'))
                item['derivative_path'] = (INBOX / derivative_name).relative_to(h.ROOT).as_posix()
                item['derivative_sha256'] = hashlib.sha256(derivative.encode('utf-8')).hexdigest()
            else:
                item['derivative_status'] = 'blocked-potential-secret; no text derivative written'
        # Inbox is ignored/noncanonical; even blocked originals are never persisted by ingestion.
        preserve(INBOX / name, data)
        inventory.append(item)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    output = {'date':'2026-10-03', 'timezone':'Asia/Calcutta (IST)', 'files':inventory,
              'boundary':'Copies are noncanonical ignored intake only; no source preservation/memory/views applied. Findings contain pattern/line metadata, never matched values.'}
    h.check_secret(h.encode(output))
    h.atomic_write(EVIDENCE / 'input-inventory.json', h.encode(output))
    print(h.encode(output), end='')


if __name__ == '__main__':
    main()
