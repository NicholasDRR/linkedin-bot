"""
Build script for LinkedIn Auto Connector Bot
Run this script to generate the executable
"""

import subprocess
import sys
import os

def build_executable():
    """Build the executable using PyInstaller"""
    
    print("🔨 Iniciando build do executável...")
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--onefile",  # Create a single executable file
        "--windowed",  # No console window (GUI only)
        "--name=LinkedIn_Auto_Connector_Bot",  # Name of the executable
        "--distpath=dist",  # Output directory
        "--workpath=build",  # Work directory
        "--specpath=.",  # Spec file location
        "--clean",  # Clean cache
        "linkedin_bot_gui.py"  # Main script
    ]
    
    try:
        # Run PyInstaller
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Build concluído com sucesso!")
        print(f"📁 Executável criado em: dist/LinkedIn_Auto_Connector_Bot.exe")
        
        # Show output
        if result.stdout:
            print("\n📋 Output:")
            print(result.stdout)
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro durante o build: {e}")
        if e.stderr:
            print(f"🔍 Detalhes do erro: {e.stderr}")
        return False
    except FileNotFoundError:
        print("❌ PyInstaller não encontrado. Instale com: pip install pyinstaller")
        return False
    
    return True

def install_dependencies():
    """Install required dependencies"""
    print("📦 Instalando dependências...")
    
    try:
        # Update pip first
        print("🔄 Atualizando pip...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                      check=True, capture_output=True)
        
        # Install dependencies
        print("📦 Instalando dependências do requirements.txt...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        
        # Verify PyInstaller installation
        print("✅ Verificando PyInstaller...")
        result = subprocess.run([sys.executable, "-m", "pip", "show", "pyinstaller"], 
                               capture_output=True, text=True)
        if "Version:" in result.stdout:
            version = result.stdout.split("Version: ")[1].split("\n")[0]
            print(f"✅ PyInstaller {version} instalado com sucesso!")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências: {e}")
        print("💡 Sugestão: Execute 'fix_pyinstaller.bat' para corrigir o problema")
        return False

def main():
    """Main build process"""
    print("🚀 LinkedIn Auto Connector Bot - Build Script")
    print("=" * 50)
    
    # Check if Chrome is installed
    try:
        import subprocess
        result = subprocess.run(['reg', 'query', 'HKEY_CURRENT_USER\\Software\\Google\\Chrome\\BLBeacon', '/v', 'version'], 
                               capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Google Chrome encontrado!")
        else:
            print("⚠️ AVISO: Google Chrome não encontrado!")
            print("📥 Baixe de: https://www.google.com/chrome/")
            print("📂 Instale o Chrome para usar o bot")
            return False
    except:
        print("⚠️ Não foi possível verificar se o Chrome está instalado")
    
    # Install dependencies
    if not install_dependencies():
        return False
    
    # Build executable
    if not build_executable():
        return False
    
    print("\n🎉 Build finalizado com sucesso!")
    print("📁 Você pode encontrar o executável em: dist/LinkedIn_Auto_Connector_Bot.exe")
    print("\n⚠️ IMPORTANTE:")
    print("- Certifique-se de que o Firefox está instalado")
    print("- O geckodriver.exe deve estar na mesma pasta do executável")
    print("- Teste o executável antes de distribuir")
    
    return True

if __name__ == "__main__":
    success = main()
    input("\nPressione Enter para continuar...")
    sys.exit(0 if success else 1) 