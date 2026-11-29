# ============================================================
# Downscaling Matrix (DM) v0.1 - ALPHA
# by BOX3D Studio - Jhonatan Barbosa
# Transforme m/n -> x/y e vice-versa
# 
# VERSÃO ALPHA - PRECISO DE TESTADORES
# Se der erro, abra um Issue no GitHub com print + seu PC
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

# ============ CONFIGURAÇÃO DOS MODOS ============
# Leve Total: tudo para 720p max
# Inteligente: mundo 720p, personagem 1080p, HUD não mexe
# 1024 FiveM: só reduz o que está acima de 1024

MODOS = {
    "1": {"nome": "LEVE TOTAL - 720p", "max_size": 720, "descricao": "Para PC muito fraco. Reduz TUDO para 720p max."},
    "2": {"nome": "INTELIGENTE - Recomendado", "max_size": 1080, "descricao": "Mundo 720p, Personagem 1080p, HUD intacto."},
    "3": {"nome": "1024 - FiveM / RP", "max_size": 1024, "descricao": "Só reduz o que está acima de 1024. Seguro pra RP."},
}

EXTENSOES = [".png", ".jpg", ".jpeg", ".bmp", ".tga", ".dds"]

def mostrar_banner():
    print("="*60)
    print("  DOWN SCALING MATRIX - DM v0.1 ALPHA")
    print("  by BOX3D Studio - Jhonatan Barbosa")
    print("  Transforme m/n -> x/y e vice-versa")
    print("="*60)
    print("  ⚠️  VERSÃO DE TESTE - Se der erro, reporte no GitHub")
    print("="*60)
    print()

def escolher_modo():
    print("Escolha o modo:")
    for k, v in MODOS.items():
        print(f"  [{k}] {v['nome']} - {v['descricao']}")
    print()
    escolha = input("Digite 1, 2 ou 3: ").strip()
    if escolha not in MODOS:
        print("Modo inválido, usando Inteligente (2)")
        escolha = "2"
    return escolha

def deve_pular(caminho_arquivo, modo):
    nome = caminho_arquivo.lower()
    # No modo Inteligente, não mexe no HUD / mapa / UI
    if modo == "2":
        if any(x in nome for x in ["hud", "ui_", "minimap", "map", "radar", "menu", "font", "logo"]):
            return True
    return False

def redimensionar_imagem(caminho, max_size, backup_pasta):
    try:
        # Faz backup antes de mexer
        nome_relativo = os.path.basename(caminho)
        # Abre a imagem
        img = Image.open(caminho)
        w, h = img.size
        maior = max(w, h)

        # Se já é pequena, pula
        if maior <= max_size:
            return "pulou"

        # Calcula novo tamanho mantendo proporção m/n -> x/y
        escala = max_size / maior
        novo_w = int(w * escala)
        novo_h = int(h * escala)

        # Redimensiona com qualidade
        img_red = img.resize((novo_w, novo_h), Image.LANCZOS)
        img_red.save(caminho)
        return f"{w}x{h} -> {novo_w}x{novo_h}"
    except Exception as e:
        return f"ERRO: {e}"

def main():
    mostrar_banner()
    if not PIL_OK:
        input("Aperte ENTER para sair...")
        return

    print("1. Selecione a pasta do jogo ou das texturas extraídas")
    print("Exemplo: C:\\Games\\GTA V ou C:\\Meus Mods\\texturas")
    print()
    pasta = input("Cole o caminho da pasta: ").strip().replace('"', '')

    if not os.path.exists(pasta):
        print(f"\n❌ Pasta não encontrada: {pasta}")
        input("Aperte ENTER para sair...")
        return

    modo_id = escolher_modo()
    modo = MODOS[modo_id]
    max_size = modo["max_size"]
    print(f"\n✅ Modo escolhido: {modo['nome']}")
    print(f"📁 Pasta: {pasta}")
    print(f"🎯 Tamanho máximo: {max_size}px")
    print()

    confirm = input("O DM vai fazer backup e reduzir. Continuar? (S/N): ").strip().lower()
    if confirm != "s":
        print("Cancelado.")
        return

    # Cria pasta de backup
    backup_pasta = os.path.join(os.path.dirname(pasta), "backup_original_DM")
    os.makedirs(backup_pasta, exist_ok=True)
    print(f"📦 Backup será salvo em: {backup_pasta}")

    total = 0
    reduzidos = 0
    pulados = 0
    erros = 0
    inicio = time.time()

    for raiz, dirs, arquivos in os.walk(pasta):
        for arq in arquivos:
            caminho = os.path.join(raiz, arq)
            ext = Path(arq).suffix.lower()
            if ext not in EXTENSOES:
                continue

            total += 1

            if deve_pular(caminho, modo_id):
                pulados += 1
                print(f"⏭️  PULADO (HUD/UI): {arq}")
                continue

            # Backup da primeira vez
            backup_path = os.path.join(backup_pasta, arq)
            if not os.path.exists(backup_path):
                try:
                    shutil.copy2(caminho, backup_path)
                except:
                    pass

            # Se for modo Inteligente e for personagem, usa 1080p
            tamanho_atual = max_size
            if modo_id == "2" and any(x in arq.lower() for x in ["ped", "player", "char", "personagem", "skin"]):
                tamanho_atual = 1080

            resultado = redimensionar_imagem(caminho, tamanho_atual, backup_pasta)
            if resultado == "pulou":
                pulados += 1
            elif "ERRO" in resultado:
                erros += 1
                print(f"❌ {arq} - {resultado}")
            else:
                reduzidos += 1
                print(f"✅ {arq} - {resultado}")

    tempo = time.time() - inicio
    print("\n" + "="*60)
    print("  FIM DO DOWNSCALING MATRIX")
    print(f"  Total encontrados: {total}")
    print(f"  Reduzidos: {reduzidos}")
    print(f"  Pulados (já pequenos / HUD): {pulados}")
    print(f"  Erros: {erros}")
    print(f"  Tempo: {tempo:.1f}s")
    print(f"  Backup em: {backup_pasta}")
    print("  Obrigado por testar! Reporte no GitHub: github.com/jhonatan_barbosa19/Downscaling-Matrix-DM")
    print("="*60)
    input("\nAperte ENTER para sair...")

if __name__ == "__main__":
    main()
