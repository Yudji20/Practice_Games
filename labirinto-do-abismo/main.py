import os
import random
from collections import deque


PAREDE = "#"
CHAO = "."
JOGADOR = "@"
SAIDA = ">"
DESCONHECIDO = " "

RAIO_VISAO = 3
DURACAO_HABILIDADE = 5
TEMPO_RECARGA = 5


def setup():
    print("=" * 40)
    print("⚔️  LABIRINTO DO ABISMO")
    print("=" * 40)

    input("\nPressione ENTER para começar...")

    while True:
        print("\nEscolha a dificuldade:")
        print("[1] Fácil")
        print("[2] Médio")
        print("[3] Difícil")

        modo = input("\nDigite uma opção: ").strip()

        if modo in ["1", "2", "3"]:
            print("\nGerando o labirinto...")
            return int(modo)

        print("\nOpção inválida! Digite 1, 2 ou 3.")


def configuracao_jogo(modo):
    if modo == 1:
        return 10, 15, 4

    elif modo == 2:
        return 15, 25, 7

    elif modo == 3:
        return 20, 35, 10


def criar_mapa(altura, largura):
    mapa = []

    for linha in range(altura):
        nova_linha = []

        for coluna in range(largura):
            nova_linha.append(PAREDE)

        mapa.append(nova_linha)

    return mapa


def criar_sala(mapa, linha_centro, coluna_centro):
    """
    Cria uma sala de tamanho 3x3 ao redor de um ponto.
    """

    for linha in range(linha_centro - 1, linha_centro + 2):
        for coluna in range(coluna_centro - 1, coluna_centro + 2):
            mapa[linha][coluna] = CHAO


def criar_corredor(mapa, sala_atual, proxima_sala):
    linha_atual, coluna_atual = sala_atual
    linha_destino, coluna_destino = proxima_sala

    # Cria a parte vertical do corredor
    while linha_atual != linha_destino:
        mapa[linha_atual][coluna_atual] = CHAO

        if linha_atual < linha_destino:
            linha_atual += 1
        else:
            linha_atual -= 1

    # Cria a parte horizontal do corredor
    while coluna_atual != coluna_destino:
        mapa[linha_atual][coluna_atual] = CHAO

        if coluna_atual < coluna_destino:
            coluna_atual += 1
        else:
            coluna_atual -= 1

    mapa[linha_atual][coluna_atual] = CHAO


def obter_vizinhos(mapa, posicao):
    """
    Retorna as posições caminháveis ao redor de uma posição.
    """

    linha, coluna = posicao

    movimentos = [
        (-1, 0),  # Cima
        (1, 0),   # Baixo
        (0, -1),  # Esquerda
        (0, 1)    # Direita
    ]

    vizinhos = []

    for movimento_linha, movimento_coluna in movimentos:
        nova_linha = linha + movimento_linha
        nova_coluna = coluna + movimento_coluna

        if (
            0 <= nova_linha < len(mapa)
            and 0 <= nova_coluna < len(mapa[0])
            and mapa[nova_linha][nova_coluna] != PAREDE
        ):
            vizinhos.append((nova_linha, nova_coluna))

    return vizinhos


def calcular_distancias(mapa, origem):
    """
    Calcula a menor distância da origem até cada posição
    caminhável utilizando busca em largura (BFS).
    """

    fila = deque([origem])

    distancias = {
        origem: 0
    }

    while fila:
        posicao_atual = fila.popleft()

        for vizinho in obter_vizinhos(mapa, posicao_atual):
            if vizinho not in distancias:
                distancias[vizinho] = distancias[posicao_atual] + 1
                fila.append(vizinho)

    return distancias


def calcular_distancia_ate_saida(
    mapa,
    posicao_jogador,
    posicao_saida
):
    """
    Calcula a menor quantidade de passos entre o jogador
    e a saída.
    """

    distancias = calcular_distancias(
        mapa,
        posicao_jogador
    )

    return distancias.get(posicao_saida)


def encontrar_diametro_dungeon(mapa):
    """
    Encontra as duas posições caminháveis com a maior
    distância de menor caminho entre elas.
    """

    posicoes_caminhaveis = []

    for linha in range(len(mapa)):
        for coluna in range(len(mapa[linha])):
            if mapa[linha][coluna] == CHAO:
                posicoes_caminhaveis.append(
                    (linha, coluna)
                )

    maior_distancia = -1
    inicio_diametro = None
    fim_diametro = None

    for origem in posicoes_caminhaveis:
        distancias = calcular_distancias(
            mapa,
            origem
        )

        for destino, distancia in distancias.items():
            if distancia > maior_distancia:
                maior_distancia = distancia
                inicio_diametro = origem
                fim_diametro = destino

    return (
        inicio_diametro,
        fim_diametro,
        maior_distancia
    )


def gerar_dungeon(
    altura,
    largura,
    quantidade_salas
):
    mapa = criar_mapa(altura, largura)
    salas = []

    while len(salas) < quantidade_salas:
        linha = random.randint(2, altura - 3)
        coluna = random.randint(2, largura - 3)

        nova_sala = (linha, coluna)

        if nova_sala not in salas:
            criar_sala(
                mapa,
                linha,
                coluna
            )

            salas.append(nova_sala)

    # Liga cada sala à sala anterior
    for indice in range(1, len(salas)):
        sala_anterior = salas[indice - 1]
        sala_atual = salas[indice]

        criar_corredor(
            mapa,
            sala_anterior,
            sala_atual
        )

    # Coloca jogador e saída nas pontas do diâmetro
    (
        jogador,
        saida,
        distancia_diametro
    ) = encontrar_diametro_dungeon(mapa)

    mapa[jogador[0]][jogador[1]] = JOGADOR
    mapa[saida[0]][saida[1]] = SAIDA

    return (
        mapa,
        salas,
        jogador,
        saida,
        distancia_diametro
    )


def calcular_area_visivel(mapa, posicao_jogador, raio_visao):
    """
    Calcula o campo de visão usando uma BFS limitada.

    As paredes próximas ficam visíveis, mas a visão não
    atravessa uma parede para revelar o que existe atrás dela.
    """

    fila = deque([(posicao_jogador, 0)])
    posicoes_visiveis = {posicao_jogador}
    posicoes_visitadas = {posicao_jogador}

    movimentos = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    while fila:
        posicao_atual, distancia = fila.popleft()

        if distancia >= raio_visao:
            continue

        linha, coluna = posicao_atual

        for movimento_linha, movimento_coluna in movimentos:
            nova_linha = linha + movimento_linha
            nova_coluna = coluna + movimento_coluna

            if not (
                0 <= nova_linha < len(mapa)
                and 0 <= nova_coluna < len(mapa[0])
            ):
                continue

            nova_posicao = (nova_linha, nova_coluna)
            posicoes_visiveis.add(nova_posicao)

            # A parede pode ser vista, porém bloqueia a visão.
            if mapa[nova_linha][nova_coluna] == PAREDE:
                continue

            if nova_posicao not in posicoes_visitadas:
                posicoes_visitadas.add(nova_posicao)
                fila.append((nova_posicao, distancia + 1))

    return posicoes_visiveis


def mostrar_mapa_limitado(mapa, posicao_jogador, raio_visao):
    """Mostra apenas a região atualmente visível."""

    posicoes_visiveis = calcular_area_visivel(
        mapa,
        posicao_jogador,
        raio_visao
    )

    for linha in range(len(mapa)):
        for coluna in range(len(mapa[linha])):
            posicao = (linha, coluna)

            if posicao in posicoes_visiveis:
                elemento = mapa[linha][coluna]
            else:
                elemento = DESCONHECIDO

            print(elemento, end=" ")

        print()


def mostrar_mapa_completo(mapa):
    """Revela a dungeon completa quando o andar termina."""

    for linha in mapa:
        for elemento in linha:
            print(elemento, end=" ")

        print()


def limpar_terminal():
    os.system(
        "cls" if os.name == "nt" else "clear"
    )


def calcular_nova_posicao(
    posicao_jogador,
    comando
):
    linha, coluna = posicao_jogador

    if comando == "w":
        linha -= 1

    elif comando == "s":
        linha += 1

    elif comando == "a":
        coluna -= 1

    elif comando == "d":
        coluna += 1

    return linha, coluna


def movimentar_jogador(
    mapa,
    posicao_jogador,
    comando
):
    linha_atual, coluna_atual = posicao_jogador

    nova_linha, nova_coluna = calcular_nova_posicao(
        posicao_jogador,
        comando
    )

    destino = mapa[nova_linha][nova_coluna]

    # Tentar atravessar uma parede não conta como passo
    if destino == PAREDE:
        return (
            posicao_jogador,
            False,
            False,
            "Existe uma parede nesse caminho!"
        )

    encontrou_saida = destino == SAIDA

    # Limpa a posição anterior
    mapa[linha_atual][coluna_atual] = CHAO

    # Coloca o jogador na nova posição
    mapa[nova_linha][nova_coluna] = JOGADOR

    nova_posicao = (
        nova_linha,
        nova_coluna
    )

    if encontrou_saida:
        return (
            nova_posicao,
            True,
            True,
            "Você encontrou a saída!"
        )

    return (
        nova_posicao,
        False,
        True,
        ""
    )


def mostrar_estado_habilidade(
    mapa,
    posicao_jogador,
    posicao_saida,
    passos_habilidade,
    passos_recarga
):
    print("\n🔮 Sentido do Abismo:")

    if passos_habilidade > 0:
        distancia_saida = calcular_distancia_ate_saida(
            mapa,
            posicao_jogador,
            posicao_saida
        )

        print("ATIVA")
        print(
            f"Distância até a saída: "
            f"{distancia_saida} passos"
        )
        print(
            f"Duração restante: "
            f"{passos_habilidade} passos"
        )

    elif passos_recarga > 0:
        print(
            f"Recarregando: caminhe mais "
            f"{passos_recarga} passos"
        )

    else:
        print("PRONTA — pressione [E] para usar")


def atualizar_habilidade_apos_movimento(
    passos_habilidade,
    passos_recarga
):
    """
    Atualiza a duração ou a recarga depois de um
    movimento válido.
    """

    if passos_habilidade > 0:
        passos_habilidade -= 1

        if passos_habilidade == 0:
            passos_recarga = TEMPO_RECARGA

    elif passos_recarga > 0:
        passos_recarga -= 1

    return (
        passos_habilidade,
        passos_recarga
    )


def jogar(
    mapa,
    posicao_jogador,
    posicao_saida,
    modo,
    quantidade_salas,
    distancia_diametro
):
    mensagem = ""

    # A habilidade começa pronta
    passos_habilidade = 0
    passos_recarga = 0

    while True:
        limpar_terminal()

        print("=" * 40)
        print("⚔️  LABIRINTO DO ABISMO")
        print("=" * 40)

        print(f"Dificuldade: {modo}")
        print(
            f"Quantidade de salas: "
            f"{quantidade_salas}"
        )

        mostrar_mapa_limitado(
            mapa,
            posicao_jogador,
            RAIO_VISAO
        )

        mostrar_estado_habilidade(
            mapa,
            posicao_jogador,
            posicao_saida,
            passos_habilidade,
            passos_recarga
        )

        print("\nControles:")
        print("[W] Cima")
        print("[S] Baixo")
        print("[A] Esquerda")
        print("[D] Direita")
        print("[E] Usar Sentido do Abismo")
        print("[Q] Sair")

        if mensagem:
            print(f"\n{mensagem}")

        comando = input(
            "\nSua ação: "
        ).strip().lower()

        if comando == "q":
            print(
                "\nVocê abandonou o labirinto..."
            )
            break

        if comando == "e":
            if passos_habilidade > 0:
                mensagem = (
                    "O Sentido do Abismo já está ativo!"
                )

            elif passos_recarga > 0:
                mensagem = (
                    "A habilidade ainda está "
                    f"recarregando. Caminhe mais "
                    f"{passos_recarga} passos."
                )

            else:
                passos_habilidade = DURACAO_HABILIDADE

                mensagem = (
                    "Você sente a presença da saída..."
                )

            continue

        if comando not in ["w", "a", "s", "d"]:
            mensagem = "Comando inválido!"
            continue

        (
            posicao_jogador,
            encontrou_saida,
            movimento_valido,
            mensagem
        ) = movimentar_jogador(
            mapa,
            posicao_jogador,
            comando
        )

        # Somente movimentos válidos alteram a habilidade
        if movimento_valido:
            (
                passos_habilidade,
                passos_recarga
            ) = atualizar_habilidade_apos_movimento(
                passos_habilidade,
                passos_recarga
            )

        if encontrou_saida:
            limpar_terminal()

            print("=" * 40)
            print("🏆 LABIRINTO CONCLUÍDO")
            print("=" * 40)

            mostrar_mapa_completo(mapa)

            print(
                "\nVocê encontrou a saída "
                "do labirinto!"
            )

            print(
                f"Diâmetro inicial do labirinto: "
                f"{distancia_diametro} passos"
            )

            break


# ==================================================
# INÍCIO DO JOGO
# ==================================================

modo = setup()

altura, largura, quantidade_salas = configuracao_jogo(
    modo
)

(
    mapa,
    salas,
    jogador,
    saida,
    distancia_diametro
) = gerar_dungeon(
    altura,
    largura,
    quantidade_salas
)

jogar(
    mapa,
    jogador,
    saida,
    modo,
    quantidade_salas,
    distancia_diametro
)
