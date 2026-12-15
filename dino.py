"""
Jogo do Dinossauro (estilo Chrome) em Python + pygame.

Controles:
    ESPAÇO ou SETA PRA CIMA  -> pular (e reiniciar após perder)
    SETA PRA BAIXO (segurar) -> abaixar / cair mais rápido no ar
    ESC                      -> sair
"""

import os
import random
import sys

import pygame

# ----------------------------------------------------------------------
# 1) CONSTANTES
# ----------------------------------------------------------------------
LARGURA, ALTURA = 800, 300
CHAO_Y = 250                 # linha onde o dinossauro pisa
FPS = 60
GRAVIDADE = 0.6
FORCA_PULO = -12
VEL_INICIAL = 6              # velocidade inicial do jogo (pixels por frame)
VEL_MAX = 14
ARQUIVO_RECORDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recorde_dino.txt")

TEMA_DIA = {"fundo": (247, 247, 247), "fg": (83, 83, 83), "suave": (205, 205, 205)}
TEMA_NOITE = {"fundo": (32, 33, 36), "fg": (172, 172, 172), "suave": (70, 71, 76)}

# ----------------------------------------------------------------------
# 2) SPRITES EM "PIXEL ART" (cada # vira um quadradinho)
# ----------------------------------------------------------------------
SPRITE_DINO_EM_PE = [          # 20 colunas x 15 linhas (as pernas são desenhadas à parte)
    "..........########..",
    "..........##.#######",     # o '.' aqui é o olho
    "..........##########",
    "..........##########",
    "..........#####.....",
    "..........########..",
    "#.......######......",
    "##.....#########....",
    "###...###########...",
    ".#############......",
    "..############......",
    "...##########.......",
    "....########........",
    ".....#######........",
    "......#####.........",
]

SPRITE_DINO_ABAIXADO = [       # 24 colunas x 10 linhas
    "................########",
    "................##.#####",
    "................########",
    "................#####...",
    "#.......##############..",
    "##.....###############..",
    "###...################..",
    ".####################...",
    "..##################....",
    "...################.....",
]


def desenhar_sprite(tela, mapa, x, y, cor, escala=3):
    """Desenha um sprite a partir de uma lista de strings."""
    for linha, texto in enumerate(mapa):
        for coluna, caractere in enumerate(texto):
            if caractere == "#":
                pygame.draw.rect(tela, cor, (x + coluna * escala, y + linha * escala, escala, escala))


# ----------------------------------------------------------------------
# 3) CLASSES DOS OBJETOS DO JOGO
# ----------------------------------------------------------------------
class Dinossauro:
    def __init__(self):
        self.x = 50
        self.y = CHAO_Y            # y = posição dos PÉS
        self.vy = 0.0              # velocidade vertical
        self.no_chao = True
        self.abaixado = False
        self.frame = 0             # alterna entre 0 e 1 para animar as pernas
        self.contador = 0

    def pular(self):
        if self.no_chao:
            self.vy = FORCA_PULO
            self.no_chao = False

    def atualizar(self, segurando_baixo):
        self.abaixado = segurando_baixo and self.no_chao
        if not self.no_chao:
            # segurando "baixo" no ar, a gravidade fica 4x maior (queda rápida)
            self.vy += GRAVIDADE * (4 if segurando_baixo else 1)
            self.y += self.vy
            if self.y >= CHAO_Y:
                self.y = CHAO_Y
                self.vy = 0
                self.no_chao = True
        self.contador += 1
        if self.contador % 6 == 0:
            self.frame ^= 1

    def hitbox(self):
        if self.abaixado:
            return pygame.Rect(self.x + 6, self.y - 32, 62, 30)
        return pygame.Rect(self.x + 8, self.y - 52, 46, 50)

    def desenhar(self, tela, cor):
        if self.abaixado:
            desenhar_sprite(tela, SPRITE_DINO_ABAIXADO, self.x, self.y - 36, cor)
            xs_pernas, altura, y_perna = (18, 33), 6, self.y - 6
        else:
            desenhar_sprite(tela, SPRITE_DINO_EM_PE, self.x, self.y - 54, cor)
            xs_pernas, altura, y_perna = (18, 30), 9, self.y - 9

        if self.no_chao:   # correndo: uma perna levantada, outra no chão, alternando
            alturas = (altura, altura // 3) if self.frame == 0 else (altura // 3, altura)
        else:              # no ar: as duas pernas esticadas
            alturas = (altura, altura)
        for xp, h in zip(xs_pernas, alturas):
            pygame.draw.rect(tela, cor, (self.x + xp, y_perna, 6, h))


class Cacto:
    LARGURA_UNIT = 34

    def __init__(self, x, grande, quantidade):
        self.x = x
        self.altura = 50 if grande else 36
        self.quantidade = quantidade

    @property
    def largura(self):
        return self.LARGURA_UNIT * self.quantidade

    def atualizar(self, vel):
        self.x -= vel

    def hitbox(self):
        return pygame.Rect(self.x + 5, CHAO_Y - self.altura + 2, self.largura - 10, self.altura - 2)

    def desenhar(self, tela, cor):
        h = self.altura
        for i in range(self.quantidade):
            bx = self.x + i * self.LARGURA_UNIT
            ya = CHAO_Y - int(h * 0.55)
            pygame.draw.rect(tela, cor, (bx + 10, CHAO_Y - h, 14, h), border_radius=6)   # tronco
            pygame.draw.rect(tela, cor, (bx, ya, 12, 6))                                  # braço esq. (horizontal)
            pygame.draw.rect(tela, cor, (bx, ya - 12, 6, 18), border_radius=3)            # braço esq. (vertical)
            pygame.draw.rect(tela, cor, (bx + 22, ya - 8, 12, 6))                         # braço dir. (horizontal)
            pygame.draw.rect(tela, cor, (bx + 28, ya - 20, 6, 18), border_radius=3)       # braço dir. (vertical)


class Passaro:
    """Pterodáctilo: aparece em 3 alturas (baixo = pular, meio = abaixar, alto = passa por baixo)."""

    def __init__(self, x, y_base):
        self.x = x
        self.y = y_base - 30
        self.frame = 0
        self.contador = 0

    def atualizar(self, vel):
        self.x -= vel * 1.1
        self.contador += 1
        if self.contador % 10 == 0:
            self.frame ^= 1

    def hitbox(self):
        return pygame.Rect(self.x + 6, self.y + 6, 32, 18)

    def desenhar(self, tela, cor):
        x, y = self.x, self.y
        pygame.draw.rect(tela, cor, (x + 8, y + 10, 26, 10), border_radius=4)              # corpo
        pygame.draw.rect(tela, cor, (x + 2, y + 8, 10, 8), border_radius=3)                # cabeça
        pygame.draw.polygon(tela, cor, [(x + 2, y + 10), (x - 8, y + 13), (x + 2, y + 15)])  # bico
        pygame.draw.rect(tela, cor, (x + 34, y + 13, 8, 4))                                # cauda
        if self.frame == 0:                                                                  # asa pra cima
            asa = [(x + 14, y + 10), (x + 28, y + 10), (x + 24, y)]
        else:                                                                                # asa pra baixo
            asa = [(x + 14, y + 20), (x + 28, y + 20), (x + 24, y + 30)]
        pygame.draw.polygon(tela, cor, asa)


class Nuvem:
    def __init__(self, x):
        self.x = x
        self.y = random.randint(40, 130)

    def atualizar(self, vel):
        self.x -= vel * 0.3
        if self.x < -60:
            self.x = LARGURA + random.randint(20, 300)
            self.y = random.randint(40, 130)

    def desenhar(self, tela, cor):
        pygame.draw.ellipse(tela, cor, (self.x, self.y + 6, 50, 14))
        pygame.draw.ellipse(tela, cor, (self.x + 10, self.y, 28, 14))


# ----------------------------------------------------------------------
# 4) CLASSE PRINCIPAL DO JOGO
# ----------------------------------------------------------------------
class Jogo:
    def __init__(self):
        pygame.init()
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption("Dino Run")
        self.relogio = pygame.time.Clock()
        self.fonte = pygame.font.SysFont("couriernew", 20, bold=True)
        self.fonte_grande = pygame.font.SysFont("couriernew", 28, bold=True)
        self.recorde = self.carregar_recorde()
        self.nuvens = [Nuvem(random.randint(0, LARGURA)) for _ in range(3)]
        # pequenos "buracos/pedrinhas" do chão: [x, largura, deslocamento_y]
        self.chao = [[random.randint(0, LARGURA), random.randint(2, 12), random.randint(5, 14)] for _ in range(35)]
        self.resetar()

    # ---------- estado ----------
    def resetar(self):
        self.dino = Dinossauro()
        self.obstaculos = []
        self.vel = VEL_INICIAL
        self.pontos = 0.0
        self.distancia_proximo = 400
        self.game_over = False
        self.tema = TEMA_DIA

    def carregar_recorde(self):
        try:
            with open(ARQUIVO_RECORDE) as f:
                return int(f.read().strip())
        except (OSError, ValueError):
            return 0

    def salvar_recorde(self):
        try:
            with open(ARQUIVO_RECORDE, "w") as f:
                f.write(str(self.recorde))
        except OSError:
            pass

    # ---------- lógica ----------
    def gerar_obstaculo(self):
        if self.pontos > 300 and random.random() < 0.25:
            y_base = random.choice([235, 200, 150])
            self.obstaculos.append(Passaro(LARGURA + 20, y_base))
        else:
            self.obstaculos.append(
                Cacto(LARGURA + 20, grande=random.random() < 0.4, quantidade=random.choice([1, 1, 2, 3]))
            )

    def atualizar(self, segurando_baixo):
        self.dino.atualizar(segurando_baixo)
        self.vel = min(VEL_MAX, self.vel + 0.0015)
        self.pontos += self.vel * 0.03

        # alterna dia/noite a cada 700 pontos
        self.tema = TEMA_NOITE if (int(self.pontos) // 700) % 2 == 1 else TEMA_DIA

        # gera novos obstáculos conforme a distância percorrida
        self.distancia_proximo -= self.vel
        if self.distancia_proximo <= 0:
            self.gerar_obstaculo()
            self.distancia_proximo = random.randint(350, 650) + self.vel * 20

        for nuvem in self.nuvens:
            nuvem.atualizar(self.vel)
        for pedra in self.chao:
            pedra[0] -= self.vel
            if pedra[0] + pedra[1] < 0:
                pedra[0] = LARGURA + random.randint(0, 100)

        for obs in self.obstaculos:
            obs.atualizar(self.vel)
        self.obstaculos = [o for o in self.obstaculos if o.hitbox().right > -60]

        # colisão
        caixa = self.dino.hitbox()
        if any(caixa.colliderect(o.hitbox()) for o in self.obstaculos):
            self.game_over = True
            if int(self.pontos) > self.recorde:
                self.recorde = int(self.pontos)
                self.salvar_recorde()

    # ---------- desenho ----------
    def texto(self, msg, fonte, cor, centro=None, topright=None):
        img = fonte.render(msg, True, cor)
        rect = img.get_rect()
        if centro:
            rect.center = centro
        if topright:
            rect.topright = topright
        self.tela.blit(img, rect)

    def desenhar(self):
        t = self.tema
        self.tela.fill(t["fundo"])

        for nuvem in self.nuvens:
            nuvem.desenhar(self.tela, t["suave"])

        pygame.draw.line(self.tela, t["fg"], (0, CHAO_Y + 1), (LARGURA, CHAO_Y + 1), 2)
        for x, larg, dy in self.chao:
            pygame.draw.line(self.tela, t["fg"], (x, CHAO_Y + dy), (x + larg, CHAO_Y + dy), 2)

        for obs in self.obstaculos:
            obs.desenhar(self.tela, t["fg"])
        self.dino.desenhar(self.tela, t["fg"])

        placar = f"HI {self.recorde:05d}  {int(self.pontos):05d}"
        self.texto(placar, self.fonte, t["fg"], topright=(LARGURA - 20, 15))

        if self.game_over:
            self.texto("G A M E   O V E R", self.fonte_grande, t["fg"], centro=(LARGURA // 2, 100))
            self.texto("Pressione ESPAÇO para reiniciar", self.fonte, t["fg"], centro=(LARGURA // 2, 140))

        pygame.display.flip()

    # ---------- loop principal ----------
    def rodar(self):
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    if evento.key in (pygame.K_SPACE, pygame.K_UP):
                        if self.game_over:
                            self.resetar()
                        else:
                            self.dino.pular()

            if not self.game_over:
                teclas = pygame.key.get_pressed()
                self.atualizar(teclas[pygame.K_DOWN])

            self.desenhar()
            self.relogio.tick(FPS)


if __name__ == "__main__":
    Jogo().rodar()
