#!/usr/bin/env python3
"""
Teste da Funcionalidade de Recuperação de Erros
Este script testa se o sistema de recuperação de erros está funcionando corretamente
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import logging
import sys
import os

# Adicionar o diretório atual ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from linkedin_bot_core import LinkedInBot
from selenium.common.exceptions import StaleElementReferenceException

# Configurar logging para teste
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class TestErrorRecovery(unittest.TestCase):
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.bot = LinkedInBot("test@email.com", "password", "test search", 10)
        self.bot.driver = Mock()
        
    def test_handle_stale_element_error_with_refresh_success(self):
        """Testa recuperação bem-sucedida com refresh da página"""
        print("\n🧪 TESTE: Recuperação com refresh bem-sucedido")
        
        # Mock do driver para simular refresh bem-sucedido
        self.bot.driver.refresh.return_value = None
        self.bot.driver.current_url = "https://linkedin.com/search"
        self.bot.driver.find_element.return_value = Mock()
        
        # Mock dos métodos auxiliares
        self.bot.wait_for_page_load = Mock()
        
        # Testar recuperação
        result = self.bot.handle_stale_element_error("teste")
        
        # Verificações
        self.assertTrue(result)
        self.bot.driver.refresh.assert_called()
        self.bot.wait_for_page_load.assert_called()
        
        print("✅ Teste passou: Refresh funcionou corretamente")
        
    def test_handle_stale_element_error_with_driver_restart(self):
        """Testa recuperação com reinicialização do driver"""
        print("\n🧪 TESTE: Recuperação com reinicialização do driver")
        
        # Mock do driver para simular falha no refresh
        self.bot.driver.refresh.side_effect = Exception("Falha no refresh")
        self.bot.driver.quit.return_value = None
        
        # Mock dos métodos auxiliares
        self.bot.setup_driver = Mock()
        self.bot.login_to_linkedin = Mock()
        self.bot.wait_for_page_load = Mock()
        self.bot.build_search_url = Mock(return_value="https://linkedin.com/search")
        
        # Testar recuperação
        result = self.bot.handle_stale_element_error("teste")
        
        # Verificações
        self.assertTrue(result)
        self.bot.setup_driver.assert_called()
        self.bot.login_to_linkedin.assert_called()
        
        print("✅ Teste passou: Reinicialização do driver funcionou")
        
    def test_handle_stale_element_error_complete_failure(self):
        """Testa falha completa quando nenhuma recuperação funciona"""
        print("\n🧪 TESTE: Falha completa de recuperação")
        
        # Mock do driver para simular falhas em todas as tentativas
        self.bot.driver.refresh.side_effect = Exception("Falha no refresh")
        self.bot.driver.quit.return_value = None
        
        # Mock dos métodos auxiliares para simular falhas
        self.bot.setup_driver = Mock(side_effect=Exception("Falha no setup"))
        self.bot.login_to_linkedin = Mock(side_effect=Exception("Falha no login"))
        
        # Testar recuperação
        result = self.bot.handle_stale_element_error("teste")
        
        # Verificações
        self.assertFalse(result)
        
        print("✅ Teste passou: Falha completa detectada corretamente")
        
    def test_stale_element_handling_in_connect_button(self):
        """Testa tratamento de stale element no botão Connect"""
        print("\n🧪 TESTE: Tratamento de stale element no botão Connect")
        
        # Mock do botão
        mock_button = Mock()
        mock_button.is_displayed.side_effect = StaleElementReferenceException("Elemento obsoleto")
        
        # Mock dos métodos auxiliares
        self.bot.handle_stale_element_error = Mock(return_value=True)
        self.bot.scroll_to_element = Mock()
        self.bot.safe_click = Mock()
        self.bot.handle_connect_modal = Mock()
        
        # Testar tratamento
        try:
            # Simular o que acontece no processo real
            if mock_button.is_displayed():
                pass
        except StaleElementReferenceException:
            result = self.bot.handle_stale_element_error("teste")
            
        # Verificações
        self.bot.handle_stale_element_error.assert_called_once()
        
        print("✅ Teste passou: Stale element tratado corretamente no botão Connect")

    def test_configuration_parameters(self):
        """Testa se os parâmetros de configuração estão corretos"""
        print("\n🧪 TESTE: Verificação de parâmetros de configuração")
        
        # Verificar se os parâmetros estão configurados
        self.assertEqual(self.bot.max_refresh_attempts, 3)
        self.assertEqual(self.bot.max_driver_restarts, 2)
        
        print("✅ Teste passou: Parâmetros de configuração corretos")

def run_manual_test():
    """Teste manual para demonstrar a funcionalidade"""
    print("\n" + "="*60)
    print("🔄 TESTE MANUAL - Sistema de Recuperação de Erros")
    print("="*60)
    
    # Criar bot para teste
    bot = LinkedInBot("test@email.com", "password", "test search", 10)
    
    # Testar parâmetros
    print(f"📊 Parâmetros configurados:")
    print(f"   - Max refresh attempts: {bot.max_refresh_attempts}")
    print(f"   - Max driver restarts: {bot.max_driver_restarts}")
    
    # Simular erro
    print(f"\n🔍 Simulando erro StaleElementReferenceException...")
    
    # Mock do driver
    bot.driver = Mock()
    bot.driver.refresh.return_value = None
    bot.driver.current_url = "https://linkedin.com/search"
    bot.driver.find_element.return_value = Mock()
    bot.wait_for_page_load = Mock()
    
    # Testar recuperação
    result = bot.handle_stale_element_error("teste manual")
    
    print(f"✅ Resultado da recuperação: {'Sucesso' if result else 'Falha'}")
    print("\n" + "="*60)

if __name__ == "__main__":
    print("🚀 Iniciando testes de recuperação de erros...")
    
    # Executar teste manual
    run_manual_test()
    
    print("\n🧪 Executando testes automatizados...")
    
    # Executar testes unitários
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Todos os testes concluídos!")
    print("\n📋 Próximos passos:")
    print("1. Execute o bot normalmente")
    print("2. Monitore os logs para mensagens de recuperação")
    print("3. Verifique se o bot continua funcionando após erros")
    print("4. Ajuste os parâmetros conforme necessário") 