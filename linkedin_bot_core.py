"""
LinkedIn Bot Core - Adapted for GUI usage
"""

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException, MoveTargetOutOfBoundsException, ElementClickInterceptedException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import logging
import time
import urllib.parse

class LinkedInBot:
    def __init__(self, username, password, search_key, max_connections=80):
        self.username = username
        self.password = password
        self.search_key = search_key
        self.max_connections = max_connections
        self.driver = None
        self.should_stop = False
        self.connect_requests_sent = 0
        self.max_retries = 5
        self.max_refresh_attempts = 3  # Máximo de tentativas de refresh
        self.max_driver_restarts = 2   # Máximo de reinicializações do driver
        self.max_pages = 50  # Máximo de páginas para navegar
        self.consecutive_empty_pages = 0  # Contador de páginas consecutivas sem botões
        self.max_consecutive_empty_pages = 10  # Máximo de páginas consecutivas vazias antes de parar
        
    def build_search_url(self, search_key):
        """Build LinkedIn search URL from search key"""
        encoded_key = urllib.parse.quote(search_key)
        return f"https://www.linkedin.com/search/results/people/?keywords={encoded_key}&origin=CLUSTER_EXPANSION"
    
    def setup_driver(self):
        """Setup Chrome webdriver"""
        try:
            options = Options()
            
            # Basic options
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--window-size=1920,1080')
            
            # Additional stability options
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-plugins')
            options.add_argument('--disable-images')  # Faster loading
            
            # Remove automation flags
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            # User agent to look more natural
            options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
            
            # Use webdriver-manager to automatically download and manage ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logging.info("Driver Chrome configurado com sucesso")
        except Exception as e:
            logging.error(f"Erro ao configurar driver: {e}")
            raise
    
    def login_to_linkedin(self):
        """Login to LinkedIn"""
        try:
            self.driver.get("https://www.linkedin.com/login")
            WebDriverWait(self.driver, 20).until(EC.presence_of_element_located((By.ID, "username")))

            # Enter username
            username_field = self.driver.find_element(By.ID, "username")
            username_field.send_keys(self.username)

            # Enter password
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.password)
            password_field.send_keys(Keys.RETURN)
            
            time.sleep(5)  # Wait for the page to load or enter captcha
            WebDriverWait(self.driver, 20).until(EC.url_contains("/feed"))
            logging.info("Login realizado com sucesso no LinkedIn")
            time.sleep(5)  # Wait for the feed to load
        except Exception as e:
            logging.error(f"Erro durante login no LinkedIn: {e}")
            raise

    def scroll_down(self):
        """Scroll down the page"""
        try:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)
        except Exception as e:
            logging.error(f"Erro ao rolar página: {e}")
    
    def wait_for_page_load(self):
        """Wait for page to fully load"""
        try:
            # Wait for document ready state
            WebDriverWait(self.driver, 10).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            
            # Wait for LinkedIn specific elements to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            time.sleep(2)  # Additional buffer
            logging.info("✅ Página carregada completamente")
        except TimeoutException:
            logging.warning("⚠️ Timeout ao aguardar carregamento da página")
        except Exception as e:
            logging.error(f"❌ Erro ao aguardar carregamento: {e}")
    
    def safe_click(self, element, element_description="elemento"):
        """Safely click an element with multiple retry strategies"""
        try:
            # Scroll to element
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            time.sleep(1)
            
            # Try regular click
            try:
                WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(element))
                element.click()
                logging.info(f"✅ Clique regular em {element_description} bem-sucedido")
                return True
            except ElementClickInterceptedException:
                logging.info(f"🔄 Clique interceptado em {element_description}, tentando JavaScript...")
                self.driver.execute_script("arguments[0].click();", element)
                logging.info(f"✅ Clique JavaScript em {element_description} bem-sucedido")
                return True
            except Exception as e:
                logging.warning(f"⚠️ Erro no clique regular em {element_description}: {e}")
                # Try JavaScript as fallback
                self.driver.execute_script("arguments[0].click();", element)
                logging.info(f"✅ Clique JavaScript fallback em {element_description} bem-sucedido")
                return True
                
        except Exception as e:
            logging.error(f"❌ Falha ao clicar em {element_description}: {e}")
            return False

    def go_to_next_page(self):
        """Navigate to next page of results"""
        try:
            time.sleep(5)
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            
            next_page_button = WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.XPATH, "//button[@aria-label='Next']"))
            )
            next_page_button.click()
            logging.info("Navegando para próxima página")
            time.sleep(5)
            return True
        except (NoSuchElementException, TimeoutException) as e:
            logging.info("Não há mais páginas para processar")
            return False
        except Exception as e:
            logging.error(f"Erro ao navegar para próxima página: {e}")
            return False

    def handle_connect_button(self, button):
        """Handle connect button click with retry logic"""
        retry_count = 0
        while retry_count < self.max_retries:
            try:
                # Scroll to element to ensure it's visible
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
                time.sleep(1)
                
                # Try regular click first
                try:
                    # Wait for element to be clickable
                    WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(button))
                    button.click()
                except ElementClickInterceptedException:
                    # If regular click fails, try JavaScript click
                    logging.info("🔄 Tentando clique via JavaScript...")
                    self.driver.execute_script("arguments[0].click();", button)
                
                time.sleep(2)

                # Check if this is a standard connection (Send button appears) or custom note required
                try:
                    # Try to find "Send" button or "Send without a note" button (standard connection)
                    send_button = None
                    try:
                        send_button = WebDriverWait(self.driver, 3).until(
                            EC.element_to_be_clickable((By.XPATH, "//span[contains(@class, 'artdeco-button__text') and text()='Send']"))
                        )
                    except TimeoutException:
                        # Try to find "Send without a note" button
                        send_button = WebDriverWait(self.driver, 3).until(
                            EC.element_to_be_clickable((By.XPATH, "//span[contains(@class, 'artdeco-button__text') and text()='Send without a note']"))
                        )
                    
                    # Click send button
                    try:
                        send_button.click()
                    except ElementClickInterceptedException:
                        self.driver.execute_script("arguments[0].click();", send_button)
                    
                    logging.info("✅ Conexão padrão enviada (sem nota personalizada)")
                    self.connect_requests_sent += 1
                    time.sleep(2)
                    return True
                except TimeoutException:
                    # If Send button not found, check if "Add a note" button exists (custom note required)
                    try:
                        add_note_button = WebDriverWait(self.driver, 3).until(
                            EC.presence_of_element_located((By.XPATH, "//button[@aria-label='Add a note']"))
                        )
                        # If "Add a note" button exists, this requires custom note - skip it
                        logging.info("⏭️ Pulando conexão que requer nota personalizada")
                        # Click cancel or close the modal
                        try:
                            cancel_button = self.driver.find_element(By.XPATH, "//button[@aria-label='Dismiss']")
                            try:
                                cancel_button.click()
                            except ElementClickInterceptedException:
                                self.driver.execute_script("arguments[0].click();", cancel_button)
                        except:
                            try:
                                cancel_button = self.driver.find_element(By.XPATH, "//button[contains(@class, 'artdeco-modal__dismiss')]")
                                try:
                                    cancel_button.click()
                                except ElementClickInterceptedException:
                                    self.driver.execute_script("arguments[0].click();", cancel_button)
                            except:
                                self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                        time.sleep(2)
                        return False
                    except TimeoutException:
                        logging.error("⚠️ Não foi possível determinar tipo de conexão. Pulando.")
                        return False

            except ElementClickInterceptedException as e:
                logging.warning(f"⚠️ Elemento não clicável, tentando JavaScript... {e}")
                try:
                    self.driver.execute_script("arguments[0].click();", button)
                    time.sleep(2)
                    continue
                except Exception as js_error:
                    logging.warning(f"⚠️ JavaScript click falhou: {js_error}")
                    retry_count += 1
                    if retry_count < self.max_retries:
                        time.sleep(2)
                        continue
                    else:
                        logging.error("❌ Não foi possível clicar no elemento após tentativas")
                        break
            except StaleElementReferenceException as e:
                logging.error(f"❌ Erro stale element reference no botão Connect: {e}")
                if self.handle_stale_element_error("no handle_connect_button"):
                    retry_count += 1
                    if retry_count < self.max_retries:
                        time.sleep(2)
                        continue
                    else:
                        break
                else:
                    logging.error("❌ Falha ao recuperar do erro stale element reference")
                    break
            except Exception as e:
                logging.error(f"❌ Erro ao processar botão Connect: {e}")
                retry_count += 1
                if retry_count < self.max_retries:
                    time.sleep(2)
                    continue
                else:
                    break
        
        return False

    def handle_follow_button(self, button):
        """Handle follow button click"""
        try:
            # Scroll to element to ensure it's visible
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
            time.sleep(1)
            
            # Try regular click first
            try:
                WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(button))
                button.click()
            except ElementClickInterceptedException:
                # If regular click fails, try JavaScript click
                logging.info("🔄 Tentando clique JavaScript no Follow...")
                self.driver.execute_script("arguments[0].click();", button)
            
            logging.info("✅ Usuário seguido")
            time.sleep(1)
        except StaleElementReferenceException as e:
            logging.error(f"❌ Erro stale element reference no botão Follow: {e}")
            if self.handle_stale_element_error("no handle_follow_button"):
                return True  # Tentar novamente
            else:
                logging.error("❌ Falha ao recuperar do erro stale element reference")
                return False
        except Exception as e:
            logging.error(f"❌ Erro ao seguir usuário: {e}")

    def refresh_page(self, retries):
        """Refresh the page on error"""
        for attempt in range(1, retries + 1):
            try:
                logging.info(f"🔄 Tentativa {attempt}/{retries}: Atualizando página")
                self.driver.refresh()
                time.sleep(5)
                return True
            except Exception as e:
                logging.error(f"❌ Erro ao atualizar página: {e}")
                if attempt == retries:
                    return False
        return False

    def handle_stale_element_error(self, error_context=""):
        """Handle stale element reference error with refresh and driver restart logic"""
        logging.warning(f"⚠️ Erro stale element reference detectado {error_context}")
        
        # Primeira tentativa: refresh da página
        for refresh_attempt in range(1, self.max_refresh_attempts + 1):
            try:
                logging.info(f"🔄 Tentativa {refresh_attempt}/{self.max_refresh_attempts}: Fazendo refresh da página")
                current_url = self.driver.current_url
                self.driver.refresh()
                
                # Aguardar página carregar completamente
                self.wait_for_page_load()
                time.sleep(3)
                
                # Testar se a página está funcionando
                try:
                    self.driver.find_element(By.TAG_NAME, "body")
                    logging.info("✅ Refresh bem-sucedido, página carregada")
                    return True
                except:
                    logging.warning(f"⚠️ Página não carregou corretamente após refresh {refresh_attempt}")
                    time.sleep(2)
                    continue
                    
            except Exception as e:
                logging.error(f"❌ Erro durante refresh {refresh_attempt}: {e}")
                time.sleep(2)
        
        # Se refresh não funcionou, tentar reinicializar o driver
        for restart_attempt in range(1, self.max_driver_restarts + 1):
            try:
                logging.info(f"🔄 Tentativa {restart_attempt}/{self.max_driver_restarts}: Reinicializando driver")
                
                # Fechar driver atual
                if self.driver:
                    try:
                        self.driver.quit()
                    except:
                        pass
                
                # Aguardar um pouco antes de reinicializar
                time.sleep(5)
                
                # Reinicializar driver
                self.setup_driver()
                
                # Fazer login novamente
                self.login_to_linkedin()
                
                # Navegar para a página atual
                search_url = self.build_search_url(self.search_key)
                self.driver.get(search_url)
                self.wait_for_page_load()
                
                logging.info("✅ Driver reinicializado com sucesso")
                return True
                
            except Exception as e:
                logging.error(f"❌ Erro durante reinicialização {restart_attempt}: {e}")
                time.sleep(5)
        
        # Se nada funcionou, reportar falha
        logging.error("❌ Falha completa: não foi possível recuperar do erro stale element reference")
        return False

    def process_buttons(self):
        """Process all connect and follow buttons on current page"""
        try:
            connect_buttons_found = False
            
            # Process Connect buttons
            connect_count = 0
            while connect_count < 20:  # Limit to prevent infinite loop
                try:
                    # Multiple selectors to find Connect buttons - more robust approach
                    connect_buttons = []
                    
                    # Selector 1: Based on the provided HTML - aria-label contains "Invite" and "connect"
                    try:
                        buttons1 = self.driver.find_elements(By.XPATH, "//button[contains(@aria-label, 'Invite') and contains(@aria-label, 'to connect')]")
                        connect_buttons.extend(buttons1)
                    except:
                        pass
                    
                    # Selector 2: Button with span containing "Connect" text
                    try:
                        buttons2 = self.driver.find_elements(By.XPATH, "//button[.//span[contains(@class, 'artdeco-button__text') and text()='Connect']]")
                        connect_buttons.extend(buttons2)
                    except:
                        pass
                    
                    # Selector 3: Alternative - just span with Connect text
                    try:
                        buttons3 = self.driver.find_elements(By.XPATH, "//button[span[text()='Connect']]")
                        connect_buttons.extend(buttons3)
                    except:
                        pass
                    
                    # Selector 4: More specific - artdeco button with Connect text
                    try:
                        buttons4 = self.driver.find_elements(By.XPATH, "//button[contains(@class, 'artdeco-button') and .//span[text()='Connect']]")
                        connect_buttons.extend(buttons4)
                    except:
                        pass
                    
                    # Remove duplicates by converting to set and back to list
                    seen = set()
                    unique_buttons = []
                    for btn in connect_buttons:
                        try:
                            btn_id = btn.get_attribute('outerHTML')
                            if btn_id not in seen:
                                seen.add(btn_id)
                                unique_buttons.append(btn)
                        except:
                            unique_buttons.append(btn)  # Add anyway if can't get outerHTML
                    
                    connect_buttons = unique_buttons
                    
                    if not connect_buttons:
                        logging.info("📊 Nenhum botão Connect encontrado na página")
                        # Debug: Print page source to see what's available
                        try:
                            page_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                            logging.info(f"🔍 Total de botões na página: {len(page_buttons)}")
                            
                            # Log first few buttons for debugging
                            for i, btn in enumerate(page_buttons[:5]):
                                try:
                                    aria_label = btn.get_attribute('aria-label') or 'Sem aria-label'
                                    btn_text = btn.text or 'Sem texto'
                                    logging.info(f"🔍 Botão {i+1}: aria-label='{aria_label}', text='{btn_text}'")
                                except:
                                    logging.info(f"🔍 Botão {i+1}: Erro ao obter informações")
                        except:
                            pass
                        break
                    
                    connect_buttons_found = True
                    logging.info(f"🔍 Encontrados {len(connect_buttons)} botões Connect na página")
                    
                    # Get first available button
                    button = connect_buttons[0]
                    
                    if self.should_stop:
                        logging.info("⏹️ Bot interrompido pelo usuário")
                        return connect_buttons_found, False
                        
                    if self.connect_requests_sent >= self.max_connections:
                        logging.info(f"🎯 Limite de {self.max_connections} conexões atingido")
                        return connect_buttons_found, False
                    
                    # Check if button is still valid before clicking
                    try:
                        button.is_displayed()  # This will throw if element is stale
                        # Log button info for debugging
                        try:
                            aria_label = button.get_attribute('aria-label') or 'Sem aria-label'
                            logging.info(f"🎯 Tentando conectar: {aria_label}")
                        except:
                            logging.info("🎯 Tentando conectar com botão encontrado")
                        
                        self.handle_connect_button(button)
                        connect_count += 1
                    except StaleElementReferenceException as e:
                        logging.warning(f"⚠️ Erro stale element reference ao verificar botão Connect: {e}")
                        if self.handle_stale_element_error("ao verificar botão Connect"):
                            time.sleep(1)
                            continue
                        else:
                            logging.error("❌ Falha ao recuperar do erro stale element reference")
                            break
                    except Exception as e:
                        logging.warning(f"⚠️ Elemento ficou obsoleto, re-capturando: {e}")
                        time.sleep(1)
                        continue
                    
                    time.sleep(3)
                    
                except StaleElementReferenceException as e:
                    logging.warning(f"⚠️ Erro stale element reference ao processar botão Connect: {e}")
                    if self.handle_stale_element_error("ao processar botão Connect"):
                        time.sleep(2)
                        continue
                    else:
                        logging.error("❌ Falha ao recuperar do erro stale element reference")
                        break
                except Exception as e:
                    logging.warning(f"⚠️ Erro ao processar botão Connect: {e}")
                    time.sleep(2)
                    break
            
            # Process Follow buttons  
            follow_count = 0
            while follow_count < 10:  # Limit to prevent infinite loop
                try:
                    # Re-find buttons each time
                    follow_buttons = self.driver.find_elements(By.XPATH, "//button[span[text()='Follow']]")
                    
                    if not follow_buttons:
                        logging.info("📊 Nenhum botão Follow encontrado na página")
                        break
                    
                    # Get first available button
                    button = follow_buttons[0]
                    
                    if self.should_stop:
                        return connect_buttons_found, False
                    
                    # Check if button is still valid
                    try:
                        button.is_displayed()  # This will throw if element is stale
                        self.handle_follow_button(button)
                        follow_count += 1
                    except Exception as e:
                        logging.warning(f"⚠️ Elemento Follow ficou obsoleto: {e}")
                        time.sleep(1)
                        continue
                    
                    time.sleep(2)
                    
                except StaleElementReferenceException as e:
                    logging.warning(f"⚠️ Erro stale element reference ao processar botão Follow: {e}")
                    if self.handle_stale_element_error("ao processar botão Follow"):
                        time.sleep(2)
                        continue
                    else:
                        logging.error("❌ Falha ao recuperar do erro stale element reference")
                        break
                except Exception as e:
                    logging.warning(f"⚠️ Erro ao processar botão Follow: {e}")
                    time.sleep(2)
                    break
            
            logging.info(f"📊 Processados - Connect: {connect_count}, Follow: {follow_count}")
            return connect_buttons_found, True
            
        except Exception as e:
            logging.error(f"❌ Erro ao processar botões: {e}")
            return False, False

    def run(self):
        """Main bot execution"""
        try:
            # Setup driver
            self.setup_driver()
            
            # Login
            logging.info("🔐 Iniciando login no LinkedIn...")
            self.login_to_linkedin()
            
            # Navigate to search results
            search_url = self.build_search_url(self.search_key)
            logging.info(f"🔍 Navegando para resultados de busca: '{self.search_key}'")
            self.driver.get(search_url)
            
            # Wait for page to load completely
            self.wait_for_page_load()
            self.scroll_down()
            
            # Main processing loop
            page_count = 1
            while (not self.should_stop and 
                   self.connect_requests_sent < self.max_connections and 
                   page_count <= self.max_pages and
                   self.consecutive_empty_pages < self.max_consecutive_empty_pages):
                
                logging.info(f"📄 Processando página {page_count}")
                
                # Wait for page elements to be ready
                self.wait_for_page_load()
                
                # Process buttons on current page
                connect_buttons_found, should_continue = self.process_buttons()
                
                # Update consecutive empty pages counter
                if connect_buttons_found:
                    self.consecutive_empty_pages = 0  # Reset counter when we find buttons
                    logging.info(f"✅ Botões encontrados! Resetando contador de páginas vazias")
                else:
                    self.consecutive_empty_pages += 1
                    logging.info(f"⚠️ Página sem botões Connect. Páginas vazias consecutivas: {self.consecutive_empty_pages}/{self.max_consecutive_empty_pages}")
                
                # Check stop conditions
                if not should_continue:
                    break
                
                # Check limits before continuing
                if self.connect_requests_sent >= self.max_connections:
                    logging.info(f"🎯 Limite de {self.max_connections} conexões atingido")
                    break
                
                if page_count >= self.max_pages:
                    logging.info(f"📄 Limite máximo de {self.max_pages} páginas atingido")
                    break
                
                if self.consecutive_empty_pages >= self.max_consecutive_empty_pages:
                    logging.info(f"⏹️ Atingido limite de {self.max_consecutive_empty_pages} páginas consecutivas sem botões Connect")
                    break
                
                # Try to go to next page
                if not self.go_to_next_page():
                    logging.info("📄 Não há mais páginas disponíveis")
                    break
                    
                # Wait for new page to load
                self.wait_for_page_load()
                self.scroll_down()
                page_count += 1
            
            # Final summary
            if self.should_stop:
                logging.info("🛑 Bot interrompido pelo usuário")
            elif self.connect_requests_sent >= self.max_connections:
                logging.info(f"🎯 Limite de conexões atingido: {self.connect_requests_sent}/{self.max_connections}")
            elif page_count > self.max_pages:
                logging.info(f"📄 Limite de páginas atingido: {page_count-1}/{self.max_pages}")
            elif self.consecutive_empty_pages >= self.max_consecutive_empty_pages:
                logging.info(f"⏹️ Muitas páginas consecutivas sem botões Connect: {self.consecutive_empty_pages}")
            else:
                logging.info("📄 Todas as páginas foram processadas")
            
            logging.info(f"🎉 Bot finalizado! Total de conexões enviadas: {self.connect_requests_sent}")
            logging.info(f"📊 Estatísticas finais: {page_count-1} páginas processadas, {self.consecutive_empty_pages} páginas vazias consecutivas no final")
            
        except Exception as e:
            logging.error(f"❌ Erro durante execução do bot: {e}")
        finally:
            self.cleanup()

    def stop(self):
        """Stop the bot"""
        self.should_stop = True
        logging.info("🛑 Comando de parada recebido")

    def cleanup(self):
        """Clean up resources"""
        if self.driver:
            try:
                self.driver.quit()
                logging.info("🧹 Driver finalizado")
            except:
                pass 