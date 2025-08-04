#!/usr/bin/env python3
"""
Teste simples para verificar funcionalidade de credenciais
"""

import json
import base64
import os

def encode_credentials(username, password):
    """Encode credentials for storage"""
    try:
        credentials = {
            "username": base64.b64encode(username.encode()).decode(),
            "password": base64.b64encode(password.encode()).decode()
        }
        return credentials
    except Exception as e:
        print(f"Erro ao codificar credenciais: {e}")
        return None

def decode_credentials(credentials):
    """Decode credentials from storage"""
    try:
        username = base64.b64decode(credentials["username"]).decode()
        password = base64.b64decode(credentials["password"]).decode()
        return username, password
    except Exception as e:
        print(f"Erro ao decodificar credenciais: {e}")
        return None, None

def test_credentials():
    """Test credential encoding/decoding"""
    print("🧪 Testando funcionalidade de credenciais...")
    
    # Test data
    test_username = "test@example.com"
    test_password = "senha123"
    
    print(f"📝 Dados originais:")
    print(f"   Username: {test_username}")
    print(f"   Password: {test_password}")
    
    # Encode
    print("\n🔐 Codificando credenciais...")
    encoded = encode_credentials(test_username, test_password)
    if encoded:
        print(f"✅ Codificação bem-sucedida:")
        print(f"   Username codificado: {encoded['username']}")
        print(f"   Password codificado: {encoded['password']}")
    else:
        print("❌ Falha na codificação")
        return False
    
    # Decode
    print("\n🔓 Decodificando credenciais...")
    decoded_username, decoded_password = decode_credentials(encoded)
    if decoded_username and decoded_password:
        print(f"✅ Decodificação bem-sucedida:")
        print(f"   Username decodificado: {decoded_username}")
        print(f"   Password decodificado: {decoded_password}")
    else:
        print("❌ Falha na decodificação")
        return False
    
    # Verify
    print("\n✅ Verificando integridade...")
    if decoded_username == test_username and decoded_password == test_password:
        print("✅ Dados íntegros! Codificação/decodificação funcionando corretamente.")
        return True
    else:
        print("❌ Dados corrompidos! Problema na codificação/decodificação.")
        return False

def test_file_operations():
    """Test file save/load operations"""
    print("\n📁 Testando operações de arquivo...")
    
    credentials_file = "test_credentials.json"
    test_username = "file_test@example.com"
    test_password = "file_password123"
    
    try:
        # Save to file
        print("💾 Salvando credenciais em arquivo...")
        encoded = encode_credentials(test_username, test_password)
        with open(credentials_file, 'w') as f:
            json.dump(encoded, f)
        print("✅ Credenciais salvas com sucesso")
        
        # Load from file
        print("📂 Carregando credenciais do arquivo...")
        with open(credentials_file, 'r') as f:
            loaded_encoded = json.load(f)
        
        decoded_username, decoded_password = decode_credentials(loaded_encoded)
        
        if decoded_username == test_username and decoded_password == test_password:
            print("✅ Arquivo carregado e decodificado corretamente")
            success = True
        else:
            print("❌ Erro ao carregar/decodificar arquivo")
            success = False
        
        # Clean up
        if os.path.exists(credentials_file):
            os.remove(credentials_file)
            print("🗑️ Arquivo de teste removido")
        
        return success
        
    except Exception as e:
        print(f"❌ Erro nas operações de arquivo: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Teste de Funcionalidade de Credenciais")
    print("=" * 50)
    
    # Test encoding/decoding
    test1 = test_credentials()
    
    # Test file operations
    test2 = test_file_operations()
    
    print("\n" + "=" * 50)
    print("📊 RESULTADO DOS TESTES:")
    print("=" * 50)
    
    if test1 and test2:
        print("🎉 TODOS OS TESTES PASSARAM!")
        print("✅ Funcionalidade de credenciais está funcionando corretamente!")
        return True
    else:
        print("❌ ALGUNS TESTES FALHARAM!")
        print("🔧 Verifique os erros acima")
        return False

if __name__ == "__main__":
    success = main()
    input(f"\n{'✅ Pressione Enter para continuar...' if success else '❌ Pressione Enter para sair...'}")
    exit(0 if success else 1) 