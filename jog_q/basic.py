
import pygame
from pygame.locals import *
from  sys import exit
from random import randint

pygame.init()
#=================================
# VARIÁVEIS
pygame.mixer.music.set_volume(0.3)
musica_de_fundo = pygame.mixer.music.load('musica_de_fundo.mp3')
pygame.mixer.music.play(-1)

colisao = pygame.mixer.Sound('coin.wav')
colisao.set_volume(1)

largura = 1280
altura = 720

x = largura/2
y = altura/2

x_azul = randint(50, 1230)
y_azul = randint(50, 670)

font = pygame.font.SysFont('gabriola', 40, True, True)
pontos = 0

#==================================

tela = pygame.display.set_mode((largura, altura))
pygame.display.set_caption('jogo')
relogio = pygame.time.Clock()


#==================================
while True:
    relogio.tick(60)
    tela.fill((100, 100, 100))
    mensagem = f'Pontos: {pontos}'
    text_formatado = font.render(mensagem, True, (255, 255, 255))
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            exit()

    '''
        if event.type == KEYDOWN:
            if event.key == K_a:
                x = x - 50
            if event.key == K_d:
                x = x + 50

            if event.key == K_s:
                y = y + 50
            if event.key == K_w:
                y = y - 50

    '''
        
    if pygame.key.get_pressed()[K_a]:
        x = x - 5
    if pygame.key.get_pressed()[K_d]:
        x = x + 5
    if pygame.key.get_pressed()[K_s]:
        y = y + 5
    if pygame.key.get_pressed()[K_w]:
        y = y - 5
            

    q_ver = pygame.draw.rect(tela, (255, 0, 0), (x, y, 50, 50))
    q_azul = pygame.draw.rect(tela, (0, 0, 255), (x_azul, y_azul, 50, 50))
#============================================
#SISTEMA DE COLISÃO

    if q_ver.colliderect(q_azul):
        x_azul = randint(50, 1230)
        y_azul = randint(50, 670)
        pontos = pontos + 1
        colisao.play()

    tela.blit(text_formatado, (1060, 50))

#=============================================
    if x >= largura:
        x = 0
    if x < 0:
        x = largura
    if y >= altura:
        y = 0
    if y < 0:
        y = altura

    #pygame.draw.circle(tela, (0, 255, 0), (100, 100), (50))
    #pygame.draw.line(tela, (0, 0, 255), (0, 300), (640, 300), (5))


    pygame.display.update()