"""
Simple build script for LinkedIn Auto Connector Bot
"""

import subprocess
import sys
import os

def main():
    """Simple build process"""
    print("🔨 LinkedIn Auto Connector Bot - Build Simples")
    print("=" * 50)
    
    # Check if Chrome is installed
    print("🔍 Verificando se o Chrome está instalado...")
    try:
        import subprocess
        result = subprocess.run(['reg', 'query', 'HKEY_CURRENT_USER\\Software\\Google\\Chrome\\BLBeacon', '/v', 'version'], 
                               capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Google Chrome encontrado!")
        else:
            print("❌ Google Chrome não encontrado!")
            print("📥 Instale o Chrome de: https://www.google.com/chrome/")
            return False
    except:
        print("⚠️ Não foi possível verificar o Chrome, continuando...")
    
    # Try to build directly
    print("🔨 Gerando executável...")
    
    cmd = [
        "pyinstaller",
        "--onefile",
        "--windowed", 
        "--name=LinkedIn_Auto_Connector_Bot",
        "--distpath=dist",
        "--clean",
        "linkedin_bot_gui.py"
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Build concluído com sucesso!")
        print(f"📁 Executável: dist/LinkedIn_Auto_Connector_Bot.exe")
        
        # Check if file was created
        if os.path.exists("dist/LinkedIn_Auto_Connector_Bot.exe"):
            size = os.path.getsize("dist/LinkedIn_Auto_Connector_Bot.exe")
            size_mb = size / (1024 * 1024)
            print(f"📊 Tamanho: {size_mb:.1f} MB")
            return True
        else:
            print("❌ Arquivo executável não foi criado!")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro durante build: {e}")
        if e.stderr:
            print(f"🔍 Detalhes: {e.stderr}")
        return False
    except FileNotFoundError:
        print("❌ PyInstaller não encontrado!")
        print("📦 Instale com: pip install pyinstaller")
        return False

if __name__ == "__main__":
    success = main()
    input(f"\n{'✅ Pressione Enter para sair...' if success else '❌ Pressione Enter para sair...'}")
    sys.exit(0 if success else 1) 