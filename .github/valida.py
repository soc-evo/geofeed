import csv, ipaddress, re, sys

NOSSOS = [ipaddress.ip_network(p) for p in [
    "177.131.5.0/24",
    "143.0.20.0/22"
]]

erros, vistos, linhas = [], set(), 0
with open(sys.argv[1], encoding="utf-8") as f:
    for n, r in enumerate(csv.reader(f), 1):
        if not r or r[0].lstrip().startswith("#"):
            continue
        linhas += 1
        if len(r) != 5:
            erros.append(f"linha {n}: esperado 5 campos, achei {len(r)}"); continue
        try:
            net = ipaddress.ip_network(r[0].strip(), strict=True)
        except ValueError as e:
            erros.append(f"linha {n}: prefixo invalido ({e})"); continue
        if not any(net.version == b.version and net.subnet_of(b) for b in NOSSOS):
            erros.append(f"linha {n}: {net} fora dos nossos blocos")
        if net in vistos:
            erros.append(f"linha {n}: {net} duplicado")
        vistos.add(net)
        pais, reg = r[1].strip(), r[2].strip()
        if not re.fullmatch(r"[A-Z]{2}", pais):
            erros.append(f"linha {n}: pais '{pais}' invalido (ISO 3166-1, ex: BR)")
        if reg and not re.fullmatch(rf"{pais}-[A-Z0-9]{{1,3}}", reg):
            erros.append(f"linha {n}: regiao '{reg}' invalida (ISO 3166-2, ex: BR-MG)")

if linhas == 0:
    erros.append("nenhum prefixo no arquivo")
print("\n".join(erros) or f"geofeed ok ({linhas} prefixo(s))")
sys.exit(1 if erros else 0)
