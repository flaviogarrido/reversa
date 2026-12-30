#!/usr/bin/env python3
"""Mede os dois sistemas comparados no relatorio de 2026-12-23.

Uso (na raiz do Reversa):
  python evolucao/reducao-de-tokens/medir-relatorio-2026-12-23.py <clone-de-mattpocock/skills> [saida.json]

Le os arquivos direto dos objetos do git (nao da pasta de trabalho), num commit fixo.
"Tokens" = caracteres / 4: e uma ESTIMATIVA.
"""
import json, re, subprocess, sys, pathlib, statistics

REVERSA = "."
REFS = {  # commit medido de cada recorte
    "mattpocock": "6634aff3416b6cd9cc6ac825ab68349096ff35eb",
    "reversa": "dbd4822dd4cb6e73d1bafb8de4693fbb4084c94d",
    "reversa_antes": "590cda9",   # antes de marcar os agentes (31/07/2026)
    "reversa_depois": "28a4a3e",  # fim da otimizacao (31/07/2026)
}

def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout

def ler_arvore(repo, ref, *caminhos):
    """{caminho: texto} de todos os arquivos sob os caminhos, no commit ref."""
    nomes = git(repo, "ls-tree", "-r", "-z", "--name-only", ref, "--", *caminhos).decode().split("\0")
    nomes = [n for n in nomes if n]
    p = subprocess.run(["git", "-C", repo, "cat-file", "--batch"],
                       input="".join(f"{ref}:{n}\n" for n in nomes).encode(),
                       capture_output=True, check=True).stdout
    out, i = {}, 0
    for n in nomes:
        fim = p.index(b"\n", i)
        tam = int(p[i:fim].split()[-1])
        out[n] = p[fim + 1:fim + 1 + tam].decode("utf-8", "replace").replace("\r\n", "\n")
        i = fim + 1 + tam + 1
    return out

def frontmatter(t):
    m = re.match(r"^---\n(.*?)\n---", t, re.S)
    return m.group(1) if m else ""

def descricao(fm):
    """Valor de description, inclusive quando ocupa varias linhas."""
    m = re.search(r"^description:[ \t]*(.*(?:\n[ \t]+.*|\n(?=[ \t]*\n))*)", fm, re.M)
    if not m:
        return ""
    v = " ".join(m.group(1).split())
    v = re.sub(r"^[>|][+-]?\s*", "", v)
    if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'":
        q = v[0]; v = v[1:-1]
        v = v.replace("''", "'") if q == "'" else v.replace('\\"', '"')
    return v

def n_linhas(t):
    return len(t.splitlines())

def medir(arquivos, pastas):
    """pastas: lista de diretorios de skill (os que tem SKILL.md) a considerar."""
    skills = []
    for d in sorted(pastas):
        fs = {n[len(d) + 1:]: t for n, t in arquivos.items() if n.startswith(d + "/")}
        fm = frontmatter(fs["SKILL.md"])
        desc = descricao(fm)
        yml = fs.get("agents/openai.yaml")
        user = bool(re.search(r"^disable-model-invocation:\s*true\s*$", fm, re.M))
        codex = bool(yml and re.search(r"^\s*allow_implicit_invocation:\s*false", yml, re.M))
        nome = d.rsplit("/", 1)[-1]
        skills.append({
            "nome": nome, "linhas_skill": n_linhas(fs["SKILL.md"]), "arquivos": len(fs),
            "linhas": sum(map(n_linhas, fs.values())), "user": user, "openai_yaml": yml is not None,
            "descasado": user != codex, "tem_desc": bool(desc),
            "chars_desc": len(desc), "cita_comando": bool(re.search(r"(?<![\w/.])/" + re.escape(nome) + r"(?![\w-])", desc)),
            "references": any(k.startswith("references/") for k in fs),
            "templates": any(k.startswith("templates/") for k in fs),
            "codigo": sum(1 for k in fs if re.search(r"\.(py|js|mjs|cjs|sh|ps1|ts)$", k)),
            "regra_nao_apagar": bool(re.search(r"Nunca apague", fs["SKILL.md"])),
            "escala": bool(re.search("\U0001F7E2|CONFIRMADO", fs["SKILL.md"])),
            "doc_level": "doc_level" in fs["SKILL.md"],
            "subagente": bool(re.search(r"(?i)subagent", fs["SKILL.md"])),
        })
    model = [s for s in skills if not s["user"]]
    linhas = [s["linhas_skill"] for s in skills]
    chars = sum(s["chars_desc"] for s in model)
    soma = lambda k: sum(s[k] for s in skills)
    return {
        "skills": len(skills), "user": len(skills) - len(model), "model": len(model),
        "arquivos": soma("arquivos"), "linhas": soma("linhas"), "linhas_skill": sum(linhas),
        "media": round(statistics.mean(linhas)), "mediana": round(statistics.median(linhas)),
        "min": min(linhas), "max": max(linhas),
        "openai_yaml": soma("openai_yaml"), "descasados": soma("descasado"),
        "user_com_desc": sum(1 for s in skills if s["user"] and s["tem_desc"]),
        "cita_comando": soma("cita_comando"),
        "chars": chars, "tokens_est": round(chars / 4),
        "chars_todas": soma("chars_desc"), "tokens_todas_est": round(soma("chars_desc") / 4),
        "com_references": soma("references"), "com_templates": soma("templates"),
        "arquivos_codigo": soma("codigo"), "com_regra_nao_apagar": soma("regra_nao_apagar"),
        "citam_escala": soma("escala"), "citam_doc_level": soma("doc_level"),
        "citam_subagente": soma("subagente"),
        "chars_por_skill": {s["nome"]: s["chars_desc"] for s in model},
        "maiores": sorted(((s["nome"], s["linhas_skill"]) for s in skills), key=lambda x: -x[1])[:5],
        "model_nomes": [s["nome"] for s in model],
    }

def pastas_de_skill(arquivos):
    return [n[:-len("/SKILL.md")] for n in arquivos if n.endswith("/SKILL.md")]

def main():
    mp = sys.argv[1]
    saida = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "medicao.json")
    r = {"refs": {}, "medicoes": {}}
    for k, ref in REFS.items():
        repo = mp if k == "mattpocock" else REVERSA
        r["refs"][k] = git(repo, "log", "-1", "--format=%h %cs", ref).decode().strip()
    m = r["medicoes"]

    mpa = ler_arvore(mp, REFS["mattpocock"], ".")
    todas = pastas_de_skill({k: v for k, v in mpa.items() if k.startswith("skills/")})
    plugin = json.loads(mpa[".claude-plugin/plugin.json"])
    dist = [s.removeprefix("./") for s in plugin["skills"]]
    m["mp_todas"] = medir(mpa, todas)
    m["mp_distribuidas"] = medir(mpa, dist)

    for k, rot in (("reversa", "rv"), ("reversa_antes", "rv_antes"), ("reversa_depois", "rv_depois")):
        a = ler_arvore(REVERSA, REFS[k], "agents")
        m[rot] = medir(a, pastas_de_skill(a))
        if k == "reversa":
            m["rv_sem_impeccable"] = medir(a, [p for p in pastas_de_skill(a) if p != "agents/impeccable"])

    # Convencoes declaradas pelo mattpocock em AGENTS.md, conferidas uma a uma
    readme = mpa["README.md"]
    promov = [p for p in todas if p.split("/")[1] in ("engineering", "productivity")]
    fora = [p for p in todas if p not in promov]
    scope = mpa.get("SCOPE.md", "")
    recusas = [k for k in mpa if k.startswith(".out-of-scope/")]
    travessao = [k for k, t in mpa.items() if k.endswith(".md") and "\u2014" in t]
    r["convencoes_mp"] = {
        "promovidas_fora_do_plugin": [p for p in promov if p not in dist],
        "nao_promovidas_no_plugin": [p for p in dist if p not in promov],
        "promovidas_sem_link_no_readme": [p for p in promov if f"{p}/SKILL.md" not in readme],
        "nao_promovidas_no_readme": [p for p in fora if f"{p}/SKILL.md" in readme],
        "promovidas_sem_pagina_docs": [p for p in promov if p.replace("skills/", "docs/") + ".md" not in mpa],
        "arquivos_md_com_travessao": travessao,
        "recusas": len(recusas),
        "recusas_fora_do_SCOPE": [k for k in recusas if k.split("/")[1] not in scope],
        "buckets": sorted({p.split("/")[1] for p in mpa if p.startswith("skills/") and p.count("/") > 1}),
        "companheiros_md": sum(1 for k in mpa if k.startswith("skills/") and k.endswith(".md")
                               and k.count("/") >= 3 and not k.endswith(("SKILL.md", "README.md"))),
    }
    antigas = m["rv_depois"]["chars_por_skill"]
    r["nove_de_julho"] = {"antes": sum(antigas.values()),
                          "hoje": sum(m["rv"]["chars_por_skill"].get(n, 0) for n in antigas)}
    jul = git(mp, "rev-list", "-1", "--before=2026-07-31", REFS["mattpocock"]).decode().strip()
    nomes = git(mp, "ls-tree", "-r", "--name-only", jul).decode().split("\n")
    r["mp_em_julho"] = {
        "commit": git(mp, "log", "-1", "--format=%h %cs", jul).decode().strip(),
        **{k: any(k in n for n in nomes) for k in ("wayfinder/SKILL", "implement-spec/", "retro/SKILL", "check-frontmatter")},
        "recusas": sum(1 for n in nomes if n.startswith(".out-of-scope/")),
    }
    r["reversa_raiz"] = {
        "glossario": [n for n in git(REVERSA, "ls-files").decode().split("\n") if re.search(r"(?i)(^|/)gloss?[aá]r[^/]*\.md$", n)],
        "pasta_recusas": [n for n in git(REVERSA, "ls-files").decode().split("\n") if re.search(r"(?i)out-of-scope|recusas", n)],
    }
    saida.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False))

if __name__ == "__main__":
    main()
