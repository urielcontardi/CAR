#!/usr/bin/env python3
"""
MIR-Concilia (Desafio 1 - InovaCAR) — Motor Deterministico do Codigo Florestal (Lei 12.651/2012)
para pequenos produtores rurais (<= 4 modulos fiscais) + gerador de cartoes em Linguagem Simples
(Guia Federal) e fluxo de Conciliacao Territorial de Divisas.

Zero alucinacao de LLM em regras legais: toda interpretacao normativa e deterministica e auditavel.
"""
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class DiagnosticoProdutor:
    cod_imovel: str
    uf: str
    bioma: str
    municipio: str
    modulos_fiscais: float
    area_ha: float
    eh_pequeno_produtor: bool
    faixa_app_consolidada_art_61a_m: Optional[int]
    dispensa_recomposicao_rl_art_67: bool
    tem_sobreposicao_critica: bool
    qtd_vizinhos_sobrepostos: int
    titulo_simples: str
    resumo_simples: str
    direitos_lei_simples: list[str]
    passos_acao: list[str]
    texto_para_audio_tts: str
    mensagem_whatsapp_vizinho: Optional[str]


def calcular_faixa_app_art_61a(mod_fiscal: float) -> Optional[int]:
    """Lei 12.651/2012, Art. 61-A, §1º a §3º — recomposicao de APP de curso d'agua consolidada ate 22/07/2008."""
    if mod_fiscal <= 1.0:
        return 5
    if mod_fiscal <= 2.0:
        return 8
    if mod_fiscal <= 4.0:
        return 15
    return None  # Acima de 4 MF segue regra geral (20m a 100m conforme largura do rio)


def diagnosticar_imovel(
    cod_imovel: str,
    uf: str,
    bioma: str,
    municipio: str,
    modulos_fiscais: float,
    area_ha: float,
    des_condic: str,
    tem_sobreposicao_critica: bool,
    qtd_vizinhos_sobrepostos: int,
    area_sobreposta_ha: float = 0.0,
) -> dict:
    eh_pequeno = modulos_fiscais <= 4.0
    faixa_app = calcular_faixa_app_art_61a(modulos_fiscais)
    dispensa_rl = eh_pequeno  # Art. 67 da Lei 12.651/2012

    direitos = []
    if eh_pequeno:
        direitos.append(
            f"Seu imóvel tem {modulos_fiscais:.2f} módulos fiscais (até 4 módulos). "
            "Pela Lei Florestal (Art. 67), você NÃO precisa recompor Reserva Legal que já estava aberta antes de 22/07/2008."
        )
        direitos.append(
            f"Se houver rio ou córrego em área já usada antes de 22/07/2008, a faixa de proteção reduzida para o seu tamanho "
            f"é de {faixa_app} metros (Art. 61-A), e não 30 metros."
        )
        direitos.append(
            "Você tem direito a apoio técnico gratuito do órgão ambiental estadual ou sindicato rural para retificar o CAR (Art. 53)."
        )
    else:
        direitos.append(
            f"Seu imóvel tem {modulos_fiscais:.2f} módulos fiscais (acima de 4). Aplica-se a regra geral de Reserva Legal e APP do bioma {bioma}."
        )

    passos = []
    msg_vizinho = None
    if tem_sobreposicao_critica:
        titulo = "Atenção: o desenho do seu sítio está encostando no do vizinho"
        resumo = (
            f"Encontramos sobreposição com {qtd_vizinhos_sobrepostos} vizinho(s) "
            f"(cerca de {area_sobreposta_ha:.2f} hectares em conflito). "
            "Isso NÃO significa que você vai perder a terra, mas precisa ser ajustado no mapa para destravar o CAR."
        )
        passos = [
            "1. Veja no mapa abaixo a faixa vermelha onde o seu desenho cruza com o do vizinho (funciona mesmo sem internet).",
            "2. Envie o convite de conciliação pelo WhatsApp para o vizinho ou leve ao sindicato rural para conferirem juntos a cerca real.",
            "3. Depois de combinarem o limite, baixe o pacote validado e envie no aplicativo oficial Meu Imóvel Rural (MIR).",
        ]
        msg_vizinho = (
            f"Olá, vizinho! Estou atualizando o meu CAR em {municipio}/{uf} ({cod_imovel}) "
            f"e o sistema mostrou que o desenho da nossa divisa está sobreposto em cerca de {area_sobreposta_ha:.2f} ha. "
            "Podemos conferir juntos a linha da cerca para corrigir no Meu Imóvel Rural sem nenhum dos dois ter problema com o banco?"
        )
    elif "notificacao" in (des_condic or "").lower():
        titulo = "Você tem um pedido de correção do governo para responder"
        resumo = (
            "O órgão ambiental analisou seu cadastro e pediu um ajuste simples. "
            "Não precisa ter medo: conferir antes aqui evita erro e mantém seu acesso ao Pronaf e ao crédito rural."
        )
        passos = [
            "1. Confira os seus direitos de pequeno produtor abaixo.",
            "2. Separe o documento pedido (recibo do CAR e comprovante de posse/matrícula).",
            "3. Envie a resposta diretamente na aba de retificação do aplicativo oficial Meu Imóvel Rural (MIR).",
        ]
    else:
        titulo = "Seu cadastro não mostra conflito crítico de divisa agora"
        resumo = f"Situação atual no órgão estadual ({uf}): {des_condic}. Guarde uma cópia offline no celular para acompanhar."
        passos = [
            "1. Mantenha seus dados de contato atualizados no Meu Imóvel Rural (MIR).",
            "2. Acompanhe o andamento da análise pelo aplicativo oficial.",
        ]

    audio_tts = (
        f"Olá! Sobre o seu imóvel em {municipio}: {titulo}. {resumo} "
        + (f"Lembre-se: como seu sítio tem até 4 módulos fiscais, a lei garante regras mais simples, com faixa reduzida de {faixa_app} metros na beira de rio consolidado. " if eh_pequeno else "")
        + "Próximo passo: " + passos[0]
    )

    diag = DiagnosticoProdutor(
        cod_imovel=cod_imovel,
        uf=uf,
        bioma=bioma,
        municipio=municipio,
        modulos_fiscais=round(modulos_fiscais, 2),
        area_ha=round(area_ha, 2),
        eh_pequeno_produtor=eh_pequeno,
        faixa_app_consolidada_art_61a_m=faixa_app,
        dispensa_recomposicao_rl_art_67=dispensa_rl,
        tem_sobreposicao_critica=tem_sobreposicao_critica,
        qtd_vizinhos_sobrepostos=qtd_vizinhos_sobrepostos,
        titulo_simples=titulo,
        resumo_simples=resumo,
        direitos_lei_simples=direitos,
        passos_acao=passos,
        texto_para_audio_tts=audio_tts,
        mensagem_whatsapp_vizinho=msg_vizinho,
    )
    return asdict(diag)


if __name__ == "__main__":
    import json
    exemplo = diagnosticar_imovel(
        cod_imovel="PR-4106407-EXEMPLO",
        uf="PR",
        bioma="Mata Atlantica",
        municipio="Cornelio Procopio",
        modulos_fiscais=1.45,
        area_ha=26.1,
        des_condic="Analisado, aguardando atendimento a notificacao",
        tem_sobreposicao_critica=True,
        qtd_vizinhos_sobrepostos=2,
        area_sobreposta_ha=3.8,
    )
    print(json.dumps(exemplo, indent=2, ensure_ascii=False))
