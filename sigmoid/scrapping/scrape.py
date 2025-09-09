import requests
from bs4 import BeautifulSoup, Tag
import time
import random

class SigaaScraper:
    def __init__(self):
        self.session = requests.Session()
        # Tor-like headers for anonymity
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; rv:102.0) Gecko/20100101 Firefox/102.0',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Connection': 'keep-alive',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Origin': 'https://sigaa.unb.br',
            'Referer': 'https://sigaa.unb.br/sigaa/public/componentes/busca_componentes.jsf'
        })
        self.base_url = 'https://sigaa.unb.br/sigaa/public/componentes/busca_componentes.jsf'
        
        # Tor-like user agents for rotation
        self.tor_user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; rv:102.0) Gecko/20100101 Firefox/102.0',
            'Mozilla/5.0 (X11; Linux x86_64; rv:102.0) Gecko/20100101 Firefox/102.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:102.0) Gecko/20100101 Firefox/102.0',
            'Mozilla/5.0 (Windows NT 10.0; rv:109.0) Gecko/20100101 Firefox/117.0',
            'Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/117.0'
        ]
    
    def rotate_user_agent(self):
        """Rotate user agent for better anonymity"""
        self.session.headers['User-Agent'] = random.choice(self.tor_user_agents)
    
    def add_random_delay(self, min_delay=1, max_delay=3):
        """Add random delay between requests"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)
        
    def get_initial_session(self):
        """Get initial session and ViewState"""
        try:
            self.rotate_user_agent()
            
            response = self.session.get(f"{self.base_url}?aba=p-ensino", timeout=30)
            response.raise_for_status()
            
            # Parse to get ViewState
            soup = BeautifulSoup(response.text, 'lxml')
            viewstate_input = soup.find('input', {'name': 'javax.faces.ViewState'})
            viewstate = 'j_id8'
            if viewstate_input and isinstance(viewstate_input, Tag):
                viewstate = viewstate_input.get('value', 'j_id8')
            
            return viewstate
        except requests.exceptions.RequestException as e:
            print(f"Failed to get initial session: {e}")
            return None
    
    def get_all_unidades(self):
        """Get all available unidades (units) with their IDs and names"""
        try:
            self.rotate_user_agent()
            self.add_random_delay()
            
            response = self.session.get(f"{self.base_url}?aba=p-ensino", timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            unidades = {}
            
            # Find the select element that contains unidades options
            # Looking for options with numeric values (unidade IDs)
            for option in soup.find_all('option'):
                if isinstance(option, Tag):
                    value = option.get('value')
                    text = option.text.strip()
                    
                    # Filter for unidade options (they have numeric values and descriptive text)
                    if value and str(value).isdigit() and len(text) > 10:  # Reasonable text length filter
                        unidades[str(value)] = text
            
            return unidades
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to get unidades: {e}")
            return {}
    
    def search_subjects(self, unidade_id='673', nivel='G', tipo='0'):
        """Search for subjects with automatic session management"""
        # Get fresh session and ViewState
        viewstate = self.get_initial_session()
        if not viewstate:
            return None
            
        data = {
            'form': 'form',
            'form:nivel': nivel,
            'form:tipo': tipo,
            'form:j_id_jsp_190531263_11': '',
            'form:j_id_jsp_190531263_13': '',
            'form:checkUnidade': 'on',
            'form:unidades': unidade_id,
            'form:btnBuscarComponentes': 'Buscar Componentes',
            'javax.faces.ViewState': viewstate
        }
        
        try:
            self.add_random_delay()
            response = self.session.post(self.base_url, data=data, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Search request failed: {e}")
            return None
    
    def parse_subjects(self, html_content):
        """Parse subjects from HTML response"""
        if not html_content:
            return []
            
        soup = BeautifulSoup(html_content, 'lxml')
        subjects = []
        
        # Find the results table
        table = soup.find('table', class_='listagem')
        if not table:
            table = soup.find('table')
            
        if table and isinstance(table, Tag):
            rows = table.find_all('tr')[1:]  # Skip header
            for row in rows:
                if isinstance(row, Tag):
                    cells = row.find_all('td')
                    if len(cells) >= 3:
                        subject = {
                            'code': cells[0].text.strip(),
                            'name': cells[1].text.strip(),
                            'type': cells[2].text.strip() if len(cells) > 2 else '',
                            'credits': cells[3].text.strip() if len(cells) > 3 else '',
                        }
                        subjects.append(subject)
        
        return subjects
    
    def scrape(self, unidade_id='673'):
        """Main scraping method with Tor-like behavior"""
        print(f"Scraping subjects for unidade {unidade_id}...")
        start_time = time.time()
        
        html_content = self.search_subjects(unidade_id)
        subjects = self.parse_subjects(html_content)
        
        print(f"Found {len(subjects)} subjects in {time.time() - start_time:.2f} seconds")
        return subjects

# Usage
if __name__ == "__main__":
    scraper = SigaaScraper()
    
    # Get all available unidades
    print("Getting all unidades...")
    unidades = scraper.get_all_unidades()
    print(f"Found {len(unidades)} unidades:")
    for unidade_id, name in list(unidades.items())[:5]:  # Show first 5
        print(f"  {unidade_id}: {name}")
    print("...")
    
    # Scrape subjects for default unidade
    subjects = scraper.scrape('673')  # Default unidade
    
    for subject in subjects[:5]:  # Print first 5
        print(f"{subject['code']} - {subject['name']} ({subject['type']})")