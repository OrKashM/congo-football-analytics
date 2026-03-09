import pandas as pd
import numpy as np
import pycountry_convert as pc


class ScrapedFeatureProcessing:

    def __init__(self, df_scraped: pd.DataFrame):

        self.df = df_scraped.copy()

    # ------------------------------------------------
    # CONTINENT FROM COUNTRY
    # ------------------------------------------------

    def get_continent(self):

        def convert(country):

            try:
                country_code = pc.country_name_to_country_alpha2(country)
                continent_code = pc.country_alpha2_to_continent_code(country_code)
                return pc.convert_continent_code_to_continent_name(continent_code)

            except Exception:
                return None

        self.df["League_continent"] = self.df["League_country"].apply(convert)

        return self


    # ------------------------------------------------
    # CONTINENT FIX
    # ------------------------------------------------

    def continent_fix(self):

        continent_fix = {
            "Wales": "Europe",
            "Scotland": "Europe",
            "Northern Ireland": "Europe",
            "DR Congo": "Africa",
            "England": "Europe"
        }

        self.df["League_continent"] = self.df["League_country"].map(continent_fix)\
            .fillna(self.df["League_continent"])

        return self


    # ------------------------------------------------
    # POSITION FROM ROLE
    # ------------------------------------------------

    def position_by_role(self):

        role_map = {
            "Goalkeeper": "GK",
            "Centre-Back": "CB",
            "Defender": "CB",
            "Left-Back": "LB",
            "Right-Back": "RB",
            "Defensive Midfield": "CM",
            "Central Midfield": "CM",
            "Midfield": "CM",
            "Right Midfield": "CM",
            "Attacking Midfield": "MO",
            "Left Winger": "W",
            "Right Winger": "W",
            "Centre-Forward": "ST",
            "Second Striker": "ST"
        }

        self.df["Position"] = self.df["Role"].map(role_map)

        return self


    # ------------------------------------------------
    # PLAYING LEVEL
    # ------------------------------------------------

    def playing_level(self):

        top5 = ["England", "Spain", "Italy", "Germany", "France"]
        top6_10 = ["Portugal", "Türkiye", "Belgium", "Netherlands", "Greece"]
        top11_15 = ["Switzerland", "Czech Republic", "Norway", "Poland", "Austria"]

        conditions = [

            # Elite
            (self.df["Division"] == "First Tier") &
            (self.df["League_country"].isin(top5)),

            # Very Good
            (self.df["Division"] == "First Tier") &
            (self.df["League_country"].isin(top6_10)),

            # Good
            (
                ((self.df["Division"] == "Second Tier") &
                 (self.df["League_country"].isin(top5 + top6_10))) |

                ((self.df["Division"] == "First Tier") &
                 (self.df["League_country"].isin(top11_15))) |

                ((self.df["Division"] == "First Tier") &
                 (self.df["League_country"] == "Saudi Arabia")) |

                ((self.df["Division"] == "First Tier") &
                 (self.df["League_continent"].isin(["Africa", "America", "North America"])))
            ),

            # Not Bad
            (
                (self.df["Division"] == "First Tier") &
                (~self.df["League_country"].isin(top5 + top6_10 + top11_15))
            )
        ]

        choices = ["Elite", "Very Good", "Good", "Not Bad"]

        self.df["Level"] = np.select(conditions, choices, default="Bad")

        return self
 


        # ------------------------------------------------
        # AGE
        # ------------------------------------------------
        
    def add_age(self):

        today = pd.Timestamp.today()
    
        birth = pd.to_datetime(
            self.df["Birth_date"],
            dayfirst=True,
            errors="coerce"
        )
    
        age = today.year - birth.dt.year
    
        before_birthday = (
            (today.month < birth.dt.month) |
            ((today.month == birth.dt.month) & (today.day < birth.dt.day))
        )
    
        age = age - before_birthday
    
        # garder NaN si Birth_date est NaT
        age[birth.isna()] = pd.NA
    
        self.df["Age"] = age
    
        return self


        # ------------------------------------------------
        # AGE GROUP
        # ------------------------------------------------
        
    def add_age_group(self):
    
        conditions = [
    
            self.df["Age"] <= 21,
            self.df["Age"].between(22, 25),
            self.df["Age"].between(26, 29),
            self.df["Age"].between(30, 33),
            self.df["Age"] >= 34
    
        ]
    
        choices = [
            "≤21 (youngs)",
            "22-25 (in progression)",
            "26-29 (prime)",
            "30-33 (experienced)",
            "≥34 (last legs)"
        ]
    
        self.df["Age_group"] = np.select(
            conditions,
            choices,
            default=pd.NA
        )
    
        return self


        # ------------------------------------------------
        # LEOPARD PLAYER STATUS
        # ------------------------------------------------
        
    def leopard_player(self):
    
        def classify(row):
    
            international = row["National Team"]
            age_group = row["Age_group"]
    
            if international == "DR Congo":
                return "First team"
    
            elif international in ["DR Congo U20", "DR Congo U23"]:
                return "Youth team"
    
            elif age_group == "≥34 (last legs)" and international != "DR Congo":
                return "Undetermined"
    
            else:
                return "Not yet"
    
        self.df["Leopard_status"] = self.df.apply(classify, axis=1)
    
        return self

        
        # ------------------------------------------------
        # MARKET VALUE
        # ------------------------------------------------
        
    def convert_market_value(self):
    
        def convert(x):
    
            if pd.isna(x):
                return np.nan
    
            x = str(x).strip().lower()
    
            if "k" in x:
                return float(x.replace("k", "")) * 1_000
    
            elif "m" in x:
                return float(x.replace("m", "")) * 1_000_000
    
            else:
                try:
                    return float(x)
                except:
                    return np.nan
    
        self.df["Market_value_eur"] = self.df["Current Market Value"].apply(convert)
    
        return self
            
    def process(self):
        (
            self
            .get_continent()
            .continent_fix()
            .position_by_role()
            .playing_level()
            .add_age()
            .add_age_group()
            .leopard_player()
            .convert_market_value()
        )
        return self.df
