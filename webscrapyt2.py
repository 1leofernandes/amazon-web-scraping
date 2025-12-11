from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time

# Configurar o navegador (Chrome, neste caso)
options = webdriver.ChromeOptions()
options.add_argument('--headless')  # Executar em modo headless
options.add_argument('--disable-gpu')  # Necessário para o headless em alguns sistemas
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')

driver = webdriver.Chrome(options=options)

# URL base e busca
url_base = 'https://www.amazon.com.br/'
produto_busca = input('Qual produto você deseja? ').replace(' ', '+')
url_busca = f'{url_base}s?k={produto_busca}'

# Lista para armazenar os produtos
lista_produtos = []

# Inicializar o driver e acessar a página de busca
driver.get(url_busca)

# Loop para percorrer as páginas
pagina_atual = 1

while True:
    print(f'Acessando página {pagina_atual}...')

    try:
        # Esperar até que os produtos estejam carregados
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "s-search-results"))
        )
        
        # Extrair os produtos
        produtos = driver.find_elements(By.XPATH, "//div[@data-component-type='s-search-result']")
        
        if not produtos:
            break

        for produto in produtos:
            try:
                titulo = produto.find_element(By.XPATH, ".//h2/a/span").text
            except:
                titulo = 'N/A'
            
            try:
                link = produto.find_element(By.XPATH, ".//a[@class='a-link-normal s-no-outline']").get_attribute("href")
            except:
                link = 'N/A'
            
            try:
                preco_whole = produto.find_element(By.XPATH, ".//span[@class='a-price-whole']").text
                preco_fraction = produto.find_element(By.XPATH, ".//span[@class='a-price-fraction']").text
                preco = f'R$ {preco_whole},{preco_fraction}'
            except:
                preco = 'N/A'
            
            lista_produtos.append([titulo, link, preco])
        
        print(f'Página {pagina_atual} processada.')
        pagina_atual += 1
        
        # Salvar o HTML da página atual para depuração
        with open(f'pagina_{pagina_atual}.html', 'w', encoding='utf-8') as file:
            file.write(driver.page_source)
        
        # Tentar acessar a próxima página
        try:
            # Localizar o botão de próxima página
            next_button = driver.find_element(By.XPATH, "//a[contains(@class, 's-pagination-next') and contains(text(), 'Próximo')]")
            if not next_button:
                print('Nenhum botão "Próxima página" encontrado. Terminando a busca.')
                break  # Se não há botão "Próxima", terminar o loop
            else:
                print(f'Botão "Próxima página" encontrado: {next_button.get_attribute("href")}')
                driver.get(next_button.get_attribute("href"))
        except Exception as e:
            print(f'Erro ao tentar acessar a próxima página: {e}')
            break
        
        # Intervalo para evitar bloqueios
        time.sleep(5)  # Aumentamos o tempo de espera para 5 segundos

    except Exception as e:
        print(f'Erro ao processar a página: {e}')
        break

# Fechar o driver
driver.quit()

# Cria o DataFrame
listacr = pd.DataFrame(lista_produtos, columns=['Nome', 'Link', 'Preço'])

# Salva o DataFrame em um arquivo CSV
listacr.to_csv('Listacr.csv', index=False)

# Exibe o DataFrame
print(listacr)
