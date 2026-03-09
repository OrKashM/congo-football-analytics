import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import re
import urllib.parse


class MyTransfermarktPerformanceScraper:

    def __init__(self, df: pd.DataFrame, firstname_col: str, lastname_col: str):

        self.df = df.copy()
        self.firstname_col = firstname_col
        self.lastname_col = lastname_col
        
        self.df[self.lastname_col] = self.df[self.lastname_col].str.capitalize()
        self.df = self.df.sort_values(by=self.lastname_col).reset_index(drop=True)

        # session HTTP
        self.session = requests.Session()
        self.headers = {"User-Agent": "Mozilla/5.0"}

        self.base_search = "https://www.transfermarkt.com/schnellsuche/ergebnis/schnellsuche?query="
        self.base_domain = "https://www.transfermarkt.com"

    # ------------------------------------------------
    # CREATE SEARCH URL
    # ------------------------------------------------

    def create_search_url(self):

        self.df["search_url"] = (
            self.df[self.firstname_col].str.strip()
            + " "
            + self.df[self.lastname_col].str.strip()
        ).apply(lambda x: self.base_search + urllib.parse.quote(x))

        return self.df


    # ------------------------------------------------
    # FETCH HTML
    # ------------------------------------------------

    def fetch_soup(self, url, retries=3):
    
        if url is None:
            return None
    
        for _ in range(retries):
    
            try:
    
                response = self.session.get(
                    url,
                    headers=self.headers,
                    timeout=10
                )
    
                if response.status_code == 200:
                    return BeautifulSoup(response.text, "html.parser")
    
            except requests.RequestException:
                pass
    
            time.sleep(1)
    
        return None


    # ------------------------------------------------
    # PROFILE URL
    # ------------------------------------------------

    def get_profile_url(self, search_url):

        soup = self.fetch_soup(search_url)

        if soup is None:
            return None

        player_link = soup.select_one("table.items tbody tr td.hauptlink a")

        if player_link:
            return urllib.parse.urljoin(self.base_domain, player_link["href"])

        return None


    # ------------------------------------------------
    # SEASON URL
    # ------------------------------------------------

    def build_season_url(self, profile_url, season=2025):

        if profile_url is None:
            return None

        url = re.sub(r"transfermarkt\.\w+", "transfermarkt.us", profile_url)
        url = url.replace("/profil/", "/leistungsdaten/")

        if "/plus/" not in url:
            url = f"{url}/plus/0?saison={season}"


        return url


    # ------------------------------------------------
    # PLAYER INFO
    # ------------------------------------------------

    def extract_team(self, soup):

        tag = soup.select_one("span.data-header__club a")

        return tag["title"] if tag else None


    def extract_league(self, soup):

        tag = soup.select_one("a.data-header__league-link img")

        return tag["title"] if tag else None


    def extract_country_league(self, soup):

        tag = soup.select_one("span.data-header__content img")

        return tag["title"] if tag else None


    def extract_league_level(self, soup):

        tag = soup.select_one("span.data-header__content")

        return tag.get_text(strip=True) if tag else None


    def extract_birthdate(self, soup):

        tag = soup.select_one(
            "span.info-table__content.info-table__content--bold a"
        )

        if tag:
            return tag.get_text(strip=True).split(" ")[0]

        return None


    def extract_position(self, soup):

        try:

            position = re.search(
                r"Position:\s*<span[^>]*>\s*(.*?)\s*</span>",
                str(soup)
            ).group(1)

            return position

        except:

            return None


    def extract_country_player(self, soup):

        imgs = soup.select(
            "span.info-table__content.info-table__content--bold img.flaggenrahmen"
        )

        countries = []

        for img in imgs:

            txt = img.find_next(string=True)

            if txt:
                countries.append(txt.strip())

        country_1 = countries[0] if len(countries) > 0 else None
        country_2 = countries[1] if len(countries) > 1 else None

        return country_1, country_2


    def extract_player_height(self, soup):

        try:

            height = re.search(
                r'Height:\s*<span[^>]*>\s*(\d{1},\d{2}\s*m)\s*</span>',
                str(soup)
            ).group(1)

            height = height.replace(",", "").replace(" m", "")

            return height

        except:

            return None


    def extract_player_foot(self, soup):

        label = soup.select(
            "span.info-table__content.info-table__content--bold"
        )

        possible = ["left", "right", "both"]

        content = " | ".join(
            span.get_text(strip=True) for span in label
        )

        items = content.split(" | ")

        for foot in possible:

            if foot in items:
                return foot

        return None


    def extract_player_market_value(self, soup):

        tag = soup.select_one(
            "a.data-header__market-value-wrapper"
        )

        if tag:

            text = tag.get_text(" ", strip=True)

            match = re.search(
                r"(\d+(?:\.\d+)?\s*[kKmM])",
                text
            )

            if match:
                return match.group(1).replace(" ", "")

        return None


    def extract_current_international(self, soup):

        for li in soup.select("li.data-header__label"):

            th_text = li.get_text(strip=True).lower()

            if (
                "current international" in th_text
                or "former international" in th_text
                or "national player" in th_text
            ):

                span = li.find(
                    "span",
                    class_="data-header__content"
                )

                if span:

                    link = span.find("a")

                    if link:
                        return link.get_text(strip=True)

        return None


    # ------------------------------------------------
    # PERFORMANCE EXTRACTION
    # ------------------------------------------------

    def extract_perf(self, soup, position):
        """Extrait les performances totales du joueur"""

        try:

            if soup is None:
                return 0, 0, 0, 0, 0

            tfoot = soup.find("tfoot")
            if not tfoot:
                return 0, 0, 0, 0, 0

            row = tfoot.find("tr")
            if not row:
                return 0, 0, 0, 0, 0

            cells = row.find_all("td")
            if len(cells) < 5:
                return 0, 0, 0, 0, 0


            # Games
            games = cells[2].get_text(strip=True)
            games = int(games) if games.isdigit() else 0


            # Goals
            goals_scored = cells[3].get_text(strip=True)
            goals_scored = int(goals_scored) if goals_scored.isdigit() else 0


            # Assists
            assists_given = cells[4].get_text(strip=True)
            assists_given = int(assists_given) if assists_given.isdigit() else 0


            # Minutes
            minutes = cells[-1].get_text(strip=True)
            minutes = re.sub(r"[^\d]", "", minutes)
            minutes = int(minutes) if minutes.isdigit() else 0


            # Clean sheets
            clean_sheets = 0

            if position == "GK" or position == "Goalkeeper":

                assists_given = 0

                clean_sheets = cells[-2].get_text(strip=True)
                clean_sheets = int(clean_sheets) if clean_sheets.isdigit() else 0


            return games, goals_scored, assists_given, clean_sheets, minutes


        except Exception as e:

            print(f"Erreur extraction performance : {e}")
            return 0, 0, 0, 0, 0


    # ------------------------------------------------
    # PROCESS PLAYER
    # ------------------------------------------------

    def process_player(self, profile_url):

        soup = self.fetch_soup(profile_url)

        if soup is None:
            return {}

        date_birth = self.extract_birthdate(soup)
        team_name = self.extract_team(soup)
        league_name = self.extract_league(soup)
        country_name = self.extract_country_league(soup)
        league_level = self.extract_league_level(soup)

        player_pos = self.extract_position(soup)
        citizenship = self.extract_country_player(soup)

        height = self.extract_player_height(soup)
        foot_player = self.extract_player_foot(soup)

        player_current_market_value = self.extract_player_market_value(soup)
        national_team = self.extract_current_international(soup)

        season_url = self.build_season_url(profile_url)

        return {

            "Birth_date": date_birth,
            "Height in cm": height,
            "Strong foot": foot_player,
            "Role": player_pos,
            "Current Market Value": player_current_market_value,
            "Club": team_name,
            "League": league_name,
            "League_country": country_name,
            "Division": league_level,
            "Citizenship": citizenship[0],
            "Other Citizenship": citizenship[1],
            "National Team": national_team,
            

            "season_url": season_url
        }


    def process_row(self, url, position):
        """Scrape une seule URL"""

        soup = self.fetch_soup(url)

        games, goals, assists, clean_sheets, minutes = self.extract_perf(soup, position)

        return {
            "Games played": games,
            "Goals scored": goals,
            "Assists given": assists,
            "Clean sheets": clean_sheets,
            "Minutes played": minutes
        }
    # ------------------------------------------------
    # MAIN LOOP
    # ------------------------------------------------

    def enrich_dataframe(self):

        profile_urls = []

        for url in self.df["search_url"]:

            print("Searching:", url)

            profile = self.get_profile_url(url)

            profile_urls.append(profile)

            time.sleep(0.4)

        self.df["profile_url"] = profile_urls

        results = []

        for url in self.df["profile_url"]:

            print("Information Scraping:", url)

            results.append(self.process_player(url))

            time.sleep(0.4)

        new_data = pd.DataFrame(results)

        self.df = pd.concat(
            [self.df.reset_index(drop=True), new_data],
            axis=1
        )
        
            
        results_perf = []

        for url, position in zip(self.df["season_url"], self.df["Role"]):
        
            print(f"Performance Scraping: {url}")
        
            results_perf.append(self.process_row(url, position))
            time.sleep(0.4)

        new_data = pd.DataFrame(results_perf)

        self.df = pd.concat(
            [self.df.reset_index(drop=True), new_data],
            axis=1
        )

        return self.df