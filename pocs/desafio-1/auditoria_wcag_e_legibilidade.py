#!/usr/bin/env python3
"""
Auditoria Numerica Automatizada — Desafio 1 (MIR-Concilia):
1) Benchmark de Linguagem Simples (Indice de Legibilidade Flesch adaptado ao Portugues — NILC/USP):
   compara texto tipico de notificacao oficial do SICAR vs cartao traduzido do MIR-Concilia.
2) Auditoria Automatizada WCAG 2.2 Nivel AA + eMAG sobre `web/index.html`:
   calculo exato de razao de contraste W3C + checkpoints de landmarks, foco, alt/aria e offline SW.
"""
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
HTML_PATH = BASE_DIR / "web" / "index.html"
CASOS_PATH = BASE_DIR / "web" / "casos_reais.json"
OUT_JSON = BASE_DIR / "auditoria_wcag_legibilidade.json"

# Texto tipico de notificacao tecnica oficial de analise dinamizada do SICAR/OEMA
NOTIFICACAO_OFICIAL_TIPICA = (
    "Prezado declarante, em decorrencia da analise dinamizada realizada nos termos da Lei Federal "
    "nº 12.651/2012 e do Decreto nº 7.830/2012, constatou-se a existencia de inconsistencias "
    "geoespaciais caracterizadas por sobreposicao parcial do perimetro autodeclarado do imovel rural "
    "com poligonos limitrofes na base oficial do SICAR, bem como divergencia na delimitacao da "
    "Area de Preservacao Permanente (APP) riparia e do remanescente de vegetacao nativa vinculado "
    "a composicao da Reserva Legal. Fica Vossa Senhoria notificada a apresentar retificacao "
    "georreferenciada e documentacao probatoria complementar na Central do Proprietario no prazo "
    "regulamentar, sob pena de pendenciamento ou suspensao cadastral com reflexos na regularidade "
    "ambiental e no acesso ao credito rural."
)


def contar_silabas_pt(palavra: str) -> int:
    w = re.sub(r"[^a-záàâãéêíóôõúç]", "", palavra.lower())
    if not w:
        return 0
    grupos = re.findall(r"[aáàâãeéêiíoóôõuú]+", w)
    return max(1, len(grupos))


def flesch_pt(texto: str) -> dict:
    """Formula Flesch adaptada ao portugues brasileiro (Martins et al., NILC/USP)."""
    frases = [s.strip() for s in re.split(r"[.!?]+", texto) if s.strip()]
    palavras = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+", texto)
    n_frases = max(1, len(frases))
    n_palavras = max(1, len(palavras))
    n_silabas = sum(contar_silabas_pt(p) for p in palavras)

    asl = n_palavras / n_frases
    asw = n_silabas / n_palavras
    score = 248.835 - 1.015 * asl - 84.6 * asw

    if score >= 75:
        faixa = "Muito facil (Ensino Fundamental I — ideal para Linguagem Simples)"
    elif score >= 50:
        faixa = "Facil / Adequado (Ensino Fundamental II)"
    elif score >= 25:
        faixa = "Dificil (Ensino Medio / Tecnico)"
    else:
        faixa = "Muito dificil (Universitario / Juridiques — barreira para pequeno produtor)"

    return {
        "palavras": n_palavras,
        "frases": n_frases,
        "media_palavras_por_frase": round(asl, 1),
        "media_silabas_por_palavra": round(asw, 2),
        "indice_flesch_pt": round(score, 1),
        "classificacao": faixa,
    }


def rel_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    def chan(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = rel_luminance(fg), rel_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def audit_wcag(html: str) -> dict:
    # Verificacao matematica exata W3C de contraste das combinacoes usadas em web/index.html
    color_pairs = [
        ("Texto principal sobre cartao", "#111827", "#FFFFFF"),
        ("Texto secundario sobre cartao", "#374151", "#FFFFFF"),
        ("Botao Gov.br primario (branco sobre azul)", "#FFFFFF", "#1351B4"),
        ("Cabecalho Gov.br (branco sobre azul escuro)", "#FFFFFF", "#0C326F"),
        ("Botao WhatsApp verde (branco sobre verde Gov)", "#FFFFFF", "#168821"),
        ("Chip de lei (verde escuro sobre verde claro)", "#14532D", "#DCFCE7"),
        ("Modo Alto Contraste (branco sobre preto)", "#FFFFFF", "#000000"),
        ("Modo Alto Contraste destaque (amarelo sobre preto)", "#FDE047", "#000000"),
    ]
    contrasts = []
    for label, fg, bg in color_pairs:
        cr = contrast_ratio(fg, bg)
        contrasts.append({
            "par": label, "fg": fg, "bg": bg, "ratio": cr,
            "passa_wcag_aa_4_5": cr >= 4.5, "passa_wcag_aaa_7_0": cr >= 7.0,
        })

    checks = {
        "lang_pt_br_declarado": 'lang="pt-BR"' in html,
        "skip_link_emag_presente": 'class="skip-link"' in html,
        "landmarks_banner_main": 'role="banner"' in html and 'role="main"' in html,
        "aria_live_feedback": 'aria-live="polite"' in html,
        "role_alert_pendencia": 'role="alert"' in html,
        "svg_acessivel_role_img_aria_label": 'role="img"' in html and 'aria-label=' in html,
        "foco_teclado_visivel_3px": "outline: 3px solid" in html,
        "alto_contraste_e_ajuste_fonte": "toggleContrast()" in html and "changeFont(" in html,
        "leitura_em_voz_alta_offline": "speechSynthesis" in html,
        "service_worker_offline_first": "serviceWorker.register" in html,
    }
    passed_checks = sum(1 for v in checks.values() if v)
    passed_contrast = sum(1 for c in contrasts if c["passa_wcag_aa_4_5"])
    score_pct = round(100.0 * (passed_checks + passed_contrast) / (len(checks) + len(contrasts)), 1)

    return {
        "score_conformidade_pct": score_pct,
        "checkpoints_estruturais_ok": f"{passed_checks}/{len(checks)}",
        "pares_contraste_wcag_aa_ok": f"{passed_contrast}/{len(contrasts)}",
        "checkpoints": checks,
        "contrastes_w3c": contrasts,
    }


def run():
    casos = json.loads(CASOS_PATH.read_text(encoding="utf-8"))
    caso_pr = casos["pr"]
    texto_mir = f"{caso_pr['titulo_simples']}. {caso_pr['resumo_simples']} " + " ".join(caso_pr["passos_acao"])

    f_antes = flesch_pt(NOTIFICACAO_OFICIAL_TIPICA)
    f_depois = flesch_pt(texto_mir)
    ganho_flesch = round(f_depois["indice_flesch_pt"] - f_antes["indice_flesch_pt"], 1)

    wcag = audit_wcag(HTML_PATH.read_text(encoding="utf-8"))

    report = {
        "benchmark_linguagem_simples_flesch_pt": {
            "antes_notificacao_tecnica_sicar": f_antes,
            "depois_mir_concilia": f_depois,
            "ganho_pontos_flesch": ganho_flesch,
            "reducao_palavras_por_frase_pct": round(
                100.0 * (1.0 - f_depois["media_palavras_por_frase"] / f_antes["media_palavras_por_frase"]), 1
            ),
        },
        "auditoria_wcag_2_2_aa_e_emag": wcag,
    }
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=== BENCHMARK DE LINGUAGEM SIMPLES (FLESCH PT-BR — NILC/USP) ===")
    print(f"  Notificacao tecnica SICAR: Flesch={f_antes['indice_flesch_pt']} | {f_antes['media_palavras_por_frase']} pal/frase -> {f_antes['classificacao']}")
    print(f"  MIR-Concilia traduzido:    Flesch={f_depois['indice_flesch_pt']} | {f_depois['media_palavras_por_frase']} pal/frase -> {f_depois['classificacao']}")
    print(f"  GANHO MEDIDO: +{ganho_flesch} pontos Flesch | -{report['benchmark_linguagem_simples_flesch_pt']['reducao_palavras_por_frase_pct']}% palavras/frase!")
    print("\n=== AUDITORIA AUTOMATIZADA WCAG 2.2 AA + eMAG ===")
    print(f"  Score global: {wcag['score_conformidade_pct']}% | Estrutural: {wcag['checkpoints_estruturais_ok']} | Contraste W3C AA: {wcag['pares_contraste_wcag_aa_ok']}")
    for c in wcag["contrastes_w3c"]:
        if not c["passa_wcag_aa_4_5"]:
            print(f"  [AJUSTAR CONTRASTE] {c['par']}: ratio={c['ratio']} (<4.5)")


if __name__ == "__main__":
    run()
