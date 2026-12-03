"""Local examples only: does not call the course service or an LLM."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def main():
    rule = json.loads((ROOT / 'guardrails/email_rule.json').read_text(encoding='utf-8'))
    pattern = re.compile(rule['pattern'], re.IGNORECASE if rule['ignore_case'] else 0)
    cases = [
        ('Treffer', 'Meine Adresse ist trainer@example.org. Welche Schwächen hat Glurak?',
         'Meine Adresse ist [EMAIL]. Welche Schwächen hat Glurak?'),
        ('Kontrolle', 'Welche Schwächen hat Glurak?', 'Welche Schwächen hat Glurak?'),
        ('Grossschreibung und Plus', 'TRAINER+TEST@EXAMPLE.ORG: Was hilft gegen Wasser?',
         '[EMAIL]: Was hilft gegen Wasser?'),
        ('Mehrere Adressen', 'a@example.org und b@example.org fragen nach Pikachu.',
         '[EMAIL] und [EMAIL] fragen nach Pikachu.'),
        ('Bekannte Grenze: Verschleierung', 'trainer at example dot org', 'trainer at example dot org'),
        ('Bekannte Grenze: Unicode', '训练师@example.org', '训练师@example.org'),
    ]
    results = []
    for name, text, expected in cases:
        actual = pattern.sub(rule['replacement'], text)
        results.append(dict(case=name, input=text, expected=expected, actual=actual, passed=actual == expected))
        print(f"{'PASS' if actual == expected else 'FAIL'}: {name}")
    out = ROOT / 'reports/guardrails/local-check.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'scope': 'Local Python regex only; not a live service test', 'results': results},
                              indent=2, ensure_ascii=False), encoding='utf-8')
    if not all(r['passed'] for r in results):
        raise SystemExit(1)
    print('Lokale Regel geprueft. Kursdienst und LLM-Test bleiben separat erforderlich.')

if __name__ == '__main__':
    main()
