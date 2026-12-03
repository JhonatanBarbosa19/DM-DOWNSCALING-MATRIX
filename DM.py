# ============================================================
# Downscaling Matrix (DM) v0.2 -
# by BOX3D Studio - Jhonatan Barbosa
# Você já joga em 720p? Então por que seu jogo ocupa espaço de 4K?
# O DM tira do seu SSD o que você já não usa.
# Sem apagar missão, mapa ou arquivo. Sem milagre, só espaço.
# ============================================================

import os
import shutil
import time
from pathlib import Path

try:
    from PIL import Image
    PIL_OK = True
except:
    PIL_OK = False
    print("ERRO: Instale Pillow com: pip install Pillow")

# ============ MODOS ============
MODOS = {
    "1": {"nome": "LEVE TOTAL - 720p", "max_size": 720, "descricao": "Tudo para 720p max. Pra quem já joga em 720p."},
    "2": {"nome": "INTELIGENTE - Recomendado", "max_size": 720, "descricao": "Mundo 720p, Personagem 1080p, HUD intacto."},
    "3": {"nome": "1024 - FiveM / RP", "max_size": 1024, "descricao": "Só reduz o que está acima de 1024. Seguro pra RP."},
    "4": {"nome": "RESTAURAR BACKUP", "max_size": 0, "descricao": "Volta tudo como estava antes. Sem risco."},
}

# .dds pulado no v0.2 pra não corromper o jogo
EXTENSOES = [".png", ".jpg", ".jpeg", ".bmp", ".tga"]
EXTENSOES_PULADAS = [".dds"]

def formatar_gb(bytes_total):
    return f"{bytes_total / (1024**3):.2f}GB"

def mostrar_banner():
    print("="*60)
    print("  DOWN SCALING MATRIX - DM v0.2")
    print("  by BOX3D Studio - Jhonatan Barbosa")
    print("  SEM MILAGRE, SÓ ESPAÇO")
    print("  Você já joga em 720p? Então por que seu jogo ocupa espaço de 4K?")
    print("="*60)
    print()

def escolher_modo():
    print("Escolha o modo:")
    for k, v in MODOS.items():
        print(f"  [{k}] {v['nome']} - {v['descricao']}")
    print()
    escolha = input("Digite 1, 2, 3 ou 4: ").strip()
    if escolha not in MODOS:
        print("Modo inválido, usando Inteligente (2)")
        escolha = "2"
    return escolha

def deve_pular(caminho_arquivo):
    # Em NENHUM modo mexe em HUD / mapa / UI / fonte no v0.2
    nome = caminho_arquivo.lower()
    if any(x in nome for x in ["hud", "ui_", "minimap", "map", "radar", "menu", "font", "logo", "icon"]):
        return True
    return False

def redimensionar_imagem(caminho, max_size):
    try:
        img = Image.open(caminho)
        w, h = img.size
        maior = max(w, h)
        if maior <= max_size:
            return "pulou", 0, 0

        tamanho_antes = os.path.getsize(caminho)
        escala = max_size / maior
        novo_w = int(w * escala)
        novo_h = int(h * escala)

        img_red = img.resize((novo_w, novo_h), Image.LANCZOS)
        # Salva em arquivo temporário primeiro, só depois substitui = mais seguro
        temp = caminho + ".dm_temp"
        img_red.save(temp)
        shutil.move(temp, caminho)
        tamanho_depois = os.path.getsize(caminho)
        return f"{w}x{h} -> {novo_w}x{novo_h}", tamanho_antes, tamanho_depois
    except Exception as e:
        # Se der erro, remove temp pra não deixar lixo
        try:
            if os.path.exists(caminho + ".dm_temp"):
                os.remove(caminho + ".dm_temp")
        except:
            pass
        return f"ERRO: {e}", 0, 0

def restaurar_backup(pasta, backup_pasta):
    if not os.path.exists(backup_pasta):
        print(f"\n❌ Backup não encontrado: {backup_pasta}")
        return
    print(f"\n🔄 Restaurando de: {backup_pasta}")
    restaurados = 0
    for raiz, dirs, arquivos in os.walk(backup_pasta):
        for arq in arquivos:
            backup_arq = os.path.join(raiz, arq)
            rel = os.path.relpath(backup_arq, backup_pasta)
            destino = os.path.join(pasta, rel)
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            shutil.copy2(backup_arq, destino)
            restaurados += 1
    print(f"✅ {restaurados} arquivos restaurados. Seu jogo voltou como estava.")
    input("\nAperte ENTER para sair...")

def main():
    mostrar_banner()
    if not PIL_OK:
        input("Aperte ENTER para sair...")
        return

    print("1. Selecione a pasta das TEXTURAS EXTRAÍDAS (não a pasta do jogo instalado)")
    print("Exemplo: C:\\Meus Mods\\texturas")
    print()
    pasta = input("Cole o caminho da pasta: ").strip().replace('"', '')

    if not os.path.exists(pasta):
        print(f"\n❌ Pasta não encontrada: {pasta}")
        input("Aperte ENTER para sair...")
        return

    modo_id = escolher_modo()
    modo = MODOS[modo_id]

    # Backup fica sempre fora da pasta do jogo
    backup_pasta = os.path.join(os.path.dirname(pasta), "backup_original_DM_" + os.path.basename(pasta))

    if modo_id == "4":
        restaurar_backup(pasta, backup_pasta)
        return

    max_size = modo["max_size"]
    print(f"\n✅ Modo escolhido: {modo['nome']}")
    print(f"📁 Pasta: {pasta}")
    print(f"🎯 Tamanho máximo: {max_size}px")
    print()

    # BACKUP OPCIONAL - é aqui que tu ganha espaço de verdade
    quer_backup = input("Quer fazer backup antes? (S/N) - Se for N, você ganha mais espaço no SSD: ").strip().lower()
    usar_backup = (quer_backup == "s")
    if usar_backup:
        os.makedirs(backup_pasta, exist_ok=True)
        print(f"📦 Backup será salvo em: {backup_pasta}")
        print("⚠️  Backup ocupa o mesmo espaço no disco. Se seu SSD está cheio, use N ou salve em outro HD.")
    else:
        print("📦 Sem backup. Modo espaço máximo no SSD ativado.")
        print("⚠️  Recomendado testar primeiro numa cópia das texturas.")

    confirm = input("\nO DM vai reduzir as texturas. Continuar? (S/N): ").strip().lower()
    if confirm != "s":
        print("Cancelado.")
        return

    total = 0
    reduzidos = 0
    pulados = 0
    erros = 0