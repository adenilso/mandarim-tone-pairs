#!/usr/bin/env python3
"""Generate the game's local MP3s with edge-tts. No Python dependency beyond stdlib.

Install edge-tts with pipx install edge-tts.
Run python3 gerar_audio.py --help for the available commands.
"""
from __future__ import annotations
import argparse
import csv
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ID_PATTERN = re.compile(r"[a-z]+[1-5](?:-[a-z]+[1-5])*\Z")

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Gera MP3 de mandarim com edge-tts a partir de audio_manifest.tsv.")
    p.add_argument("--manifest", type=Path, default=ROOT / "audio_manifest.tsv", help="Manifesto TSV (padrão: ao lado do script).")
    p.add_argument("--output", type=Path, default=ROOT / "audio", help="Pasta dos MP3 (padrão: audio/ ao lado do script).")
    p.add_argument("--voice", default="zh-CN-XiaoxiaoNeural", help="Voz do edge-tts.")
    p.add_argument("--rate", default="+0%", help="Velocidade na geração (padrão: +0%%). Ex.: --rate=-15%%.")
    p.add_argument("--include-review", action="store_true", help="Gera também leituras com alerta. Confira o áudio manualmente.")
    p.add_argument("--check", action="store_true", help="Mostra arquivos existentes e faltantes, sem gerar nada; inclui itens de revisão.")
    p.add_argument("--dry-run", action="store_true", help="Mostra os arquivos que seriam gerados, sem chamar edge-tts.")
    p.add_argument("--force", action="store_true", help="Regenera arquivos existentes válidos.")
    p.add_argument("--ids", nargs="+", help="Somente os IDs indicados, por exemplo: ma1 ma2 ma3 ma4.")
    p.add_argument("--hsk-max", type=int, choices=range(1,6), help="Somente pronúncias com pelo menos uma palavra do HSK 1 até o nível indicado.")
    p.add_argument("--delay", type=float, default=.5, help="Pausa entre chamadas, em segundos.")
    p.add_argument("--retries", type=int, default=3, help="Número máximo de tentativas por arquivo (padrão: 3).")
    p.add_argument("--timeout", type=float, default=90, help="Tempo máximo por chamada, em segundos.")
    args=p.parse_args()
    if args.delay<0 or args.retries<1 or args.timeout<=0:p.error("delay deve ser >= 0; retries e timeout devem ser positivos.")
    if args.check and args.dry_run:p.error("escolha --check ou --dry-run.")
    return args

def load_manifest(path: Path) -> list[dict[str,str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader=csv.DictReader(f,delimiter="\t")
        required={"id","pinyin","pinyin_numerico","texto","revisar","palavras","hsk_min"}
        if not required.issubset(reader.fieldnames or []):raise ValueError("Colunas obrigatórias ausentes no manifesto.")
        rows=list(reader)
    seen=set()
    for row in rows:
        key=row["id"]
        if not ID_PATTERN.fullmatch(key) or key in seen:raise ValueError(f"ID inválido ou repetido: {key}")
        if row["revisar"] not in {"0","1"} or not row["texto"].strip() or row["hsk_min"] not in {"0","1","2","3","4","5"}:
            raise ValueError(f"Linha inválida: {key}")
        seen.add(key)
    return rows

def valid_mp3(p: Path) -> bool:
    try:
        if p.stat().st_size<128:return False
        with p.open("rb") as f:header=f.read(3)
        return header.startswith(b"ID3") or (header[0]==0xFF and header[1]&0xE0==0xE0)
    except (OSError,IndexError):return False

def synthesize(row: dict[str,str], args: argparse.Namespace, exe: str) -> bool:
    target=args.output/(row["id"]+".mp3")
    for attempt in range(1,args.retries+1):
        with tempfile.NamedTemporaryFile(prefix="."+row["id"]+"-",suffix=".mp3",dir=args.output,delete=False) as f:
            tmp=Path(f.name)
        try:
            # No shell interpolation; text and filenames are passed as separate arguments.
            cmd=[exe,"--voice",args.voice,"--rate="+args.rate,"--text",row["texto"],"--write-media",str(tmp)]
            subprocess.run(cmd,check=True,timeout=args.timeout,stdout=subprocess.DEVNULL)
            if not valid_mp3(tmp):raise RuntimeError("Arquivo vazio ou sem cabeçalho MP3 reconhecível.")
            tmp.replace(target)
            return True
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired,OSError,RuntimeError) as exc:
            print(f"  tentativa {attempt}/{args.retries}: {exc}",file=sys.stderr)
            if attempt<args.retries:time.sleep(min(20,2**attempt))
        finally:
            tmp.unlink(missing_ok=True)
    return False

def main() -> int:
    args=parse_args()
    try:rows=load_manifest(args.manifest)
    except (OSError,ValueError) as exc:
        print(f"Erro no manifesto: {exc}",file=sys.stderr);return 2
    if args.ids:
        requested=set(args.ids)
        unknown=requested-{row["id"] for row in rows}
        if unknown:
            print("IDs desconhecidos: "+", ".join(sorted(unknown)),file=sys.stderr);return 2
        rows=[row for row in rows if row["id"] in requested]
    if args.hsk_max:
        rows=[r for r in rows if 0<int(r["hsk_min"])<=args.hsk_max]
    if not rows:
        print("Nenhuma pronúncia corresponde aos filtros.",file=sys.stderr);return 2
    if args.check:
        missing=[]
        for row in rows:
            if not valid_mp3(args.output/(row["id"]+".mp3")):
                missing.append(row["id"])
                print(f"FALTA {row['id']}.mp3  {row['pinyin']}"+("  [REVISAR]" if row["revisar"]=="1" else ""))
        print(f"Existentes: {len(rows)-len(missing)} / {len(rows)} | Faltantes ou inválidos: {len(missing)}")
        return 1 if missing else 0
    eligible=[r for r in rows if args.include_review or r["revisar"]=="0"]
    warned=len(rows)-len(eligible)
    if args.include_review:
        print("ATENÇÃO: ouça e confira as gravações marcadas [REVISAR]. O texto isolado pode ter pronúncia incorreta.")
    pending=[r for r in eligible if args.force or not valid_mp3(args.output/(r["id"]+".mp3"))]
    skipped=len(eligible)-len(pending)
    print(f"Seleção: {len(rows)} | já existentes: {skipped} | a gerar: {len(pending)} | revisão especial omitida: {warned}")
    if args.dry_run:
        for r in pending:print(f"{r['id']}.mp3 <- {r['texto']} ({r['pinyin']})"+(" [REVISAR]" if r["revisar"]=="1" else ""))
        return 0
    if not pending:return 0
    exe=shutil.which("edge-tts")
    if not exe:
        print("edge-tts não encontrado. Instale com: pipx install edge-tts",file=sys.stderr);return 2
    args.output.mkdir(parents=True,exist_ok=True)
    failed=[]
    for i,row in enumerate(pending,1):
        flag=" [REVISAR]" if row["revisar"]=="1" else ""
        print(f"[{i}/{len(pending)}] {row['id']} ← {row['texto']} ({row['pinyin']}){flag}",flush=True)
        if not synthesize(row,args,exe):failed.append(row["id"])
        if i<len(pending):time.sleep(args.delay)
    print(f"Gerados: {len(pending)-len(failed)} | existentes preservados: {skipped} | revisão especial omitida: {warned} | falhas: {len(failed)}")
    if failed: print("Falharam: "+", ".join(failed),file=sys.stderr)
    return 1 if failed else 0

if __name__=="__main__":
    try:sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrompido. Os arquivos já finalizados foram preservados.",file=sys.stderr);sys.exit(130)
