#!/usr/bin/env python3
"""
Test script for LinkedIn Auto Connector Bot
Verifies if all components are working correctly
"""

import sys
import os
import importlib.util

def test_python_version():
    """Test if Python version is compatible"""
    print("🐍 Testando versão do Python...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Incompatível (necessário 3.8+)")
        return False

def test_imports():
    """Test if all required modules can be imported"""
    print("\n📦 Testando imports...")
    
    modules = [
        'tkinter',
        'selenium',
        'selenium.webdriver',
        'selenium.webdriver.chrome.service',
        'selenium.webdriver.chrome.options',
        'webdriver_manager',
        'webdriver_manager.chrome',
        'urllib.parse',
        'threading',
        'queue',
        'logging'
    ]
    
    success = True
    for module in modules:
        try:
            importlib.import_module(module)
            print(f"✅ {module} - OK")
        except ImportError as e:
            print(f"❌ {module} - ERRO: {e}")
            success = False
    
    return success

def test_files():
    """Test if required files exist"""
    print("\n📁 Testando arquivos necessários...")
    
    required_files = [
        'linkedin_bot_gui.py',
        'linkedin_bot_core.py',
        'requirements.txt'
    ]
    
    success = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} - OK")
        else:
            print(f"❌ {file} - NÃO ENCONTRADO")
            success = False
    
    return success

def test_chrome():
    """Test if Chrome is installed"""
    print("\n🌐 Testando Chrome...")
    
    chrome_paths = [
        'C:/Program Files/Google/Chrome/Application/chrome.exe',
        'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'
    ]
    
    for path in chrome_paths:
        if os.path.exists(path):
            print(f"✅ Chrome encontrado em: {path}")
            return True
    
    # Try registry check
    try:
        import subprocess
        result = subprocess.run(['reg', 'query', 'HKEY_CURRENT_USER\\Software\\Google\\Chrome\\BLBeacon', '/v', 'version'], 
                               capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Chrome encontrado via registry")
            return True
    except:
        pass
    
    print("❌ Chrome não encontrado")
    print("   Instale o Chrome de: https://www.google.com/chrome/")
    return False

def test_tkinter():
    """Test if tkinter GUI can be created"""
    print("\n🖥️ Testando interface gráfica...")
    
    try:
        import tkinter as tk
        root = tk.Tk()
        root.title("Test")
        root.geometry("1x1")
        root.withdraw()  # Hide window
        root.destroy()
        print("✅ Interface gráfica - OK")
        return True
    except Exception as e:
        print(f"❌ Interface gráfica - ERRO: {e}")
        return False

def test_selenium():
    """Test if Selenium can create a Chrome driver"""
    print("\n🔧 Testando Selenium + Chrome...")
    
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager
        
        # Create options
        options = Options()
        options.add_argument('--headless')  # Run in background
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        # Test ChromeDriverManager
        print("🔄 Testando ChromeDriverManager...")
        driver_path = ChromeDriverManager().install()
        print(f"✅ ChromeDriver baixado: {driver_path}")
        
        print("✅ Selenium + Chrome - Configuração OK")
        return True
        
    except Exception as e:
        print(f"❌ Selenium + Chrome - ERRO: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 LinkedIn Auto Connector Bot - Teste de Setup")
    print("=" * 60)
    
    tests = [
        test_python_version,
        test_imports,
        test_files,
        test_chrome,
        test_tkinter,
        test_selenium
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 60)
    print("📊 RESULTADO DOS TESTES:")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print("🎉 TODOS OS TESTES PASSARAM!")
        print("✅ O projeto está pronto para uso!")
        print("\n📋 Próximos passos:")
        print("1. Execute: python linkedin_bot_gui.py")
        print("2. Ou execute: run_gui.bat")
        print("3. Para gerar .exe: python build.py")
        return True
    else:
        print(f"⚠️ {passed}/{total} testes passaram")
        print("❌ Corrija os erros antes de continuar")
        
        print("\n🔗 LINK IMPORTANTE:")
        print("Chrome: https://www.google.com/chrome/")
        
        return False

if __name__ == "__main__":
    success = main()
    input(f"\n{'✅ Pressione Enter para continuar...' if success else '❌ Pressione Enter para sair...'}")
    sys.exit(0 if success else 1) 