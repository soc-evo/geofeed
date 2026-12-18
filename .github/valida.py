import csv, ipaddress, re, sys
from pathlib import Path

NOSSOS = [ipaddress.ip_network(p) for p in [
    "177.131.5.0/24",
    "143.0.20.0/22",
    "186.194.248.0/22",
    "189.90.204.0/24",
    "189.90.204.0/32",
    "45.237.81.100/30",
    "2804:297c:c900:1000::/126"
]]

# Aceita uma pasta (padrao: geofeeds) ou um arquivo .csv
alvo = Path(sys.argv[1] if len(sys.argv) > 1 else "geofeeds")
arquivos = sorted(alvo.glob("*.csv")) if alvo.is_dir() else [alvo]

erros, vistos, linhas = [], set(), 0
if not arquivos:
    erros.append(f"nenhum .csv encontrado em {alvo}")

for arq in arquivos:
    with open(arq, encoding="utf-8") as f:
        for n, r in enumerate(csv.reader(f), 1):
            if not r or r[0].lstrip().startswith("#"):
                continue
            linhas += 1
            loc = f"{arq.name}:{n}"
            if len(r) != 5:
                erros.append(f"{loc}: esperado 5 campos, achei {len(r)}"); continue
            try:
                net = ipaddress.ip_network(r[0].strip(), strict=True)
            except ValueError as e:
                erros.append(f"{loc}: prefixo invalido ({e})"); continue
            if not any(net.version == b.version and net.subnet_of(b) for b in NOSSOS):
                erros.append(f"{loc}: {net} fora dos nossos blocos")
            if net in vistos:
                erros.append(f"{loc}: {net} duplicado")
            vistos.add(net)
            pais, reg = r[1].strip(), r[2].strip()
            if not re.fullmatch(r"[A-Z]{2}", pais):
                erros.append(f"{loc}: pais '{pais}' invalido (ISO 3166-1, ex: BR)")
            if reg and not re.fullmatch(rf"{pais}-[A-Z0-9]{{1,3}}", reg):
                erros.append(f"{loc}: regiao '{reg}' invalida (ISO 3166-2, ex: BR-MG)")

if linhas == 0 and arquivos:
    erros.append("nenhum prefixo nos arquivos")
print("\n".join(erros) or f"geofeed ok ({linhas} prefixo(s) em {len(arquivos)} arquivo(s))")
sys.exit(1 if erros else 0)
