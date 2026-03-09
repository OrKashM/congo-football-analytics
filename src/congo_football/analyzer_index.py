import pandas as pd
import numpy as np


class PlayerClassifierIndex:

    def __init__(self, df_processed: pd.DataFrame):

        self.df = df_processed.copy()

        self.level_map = {
            "Bad": 1/5,
            "Not Bad": 2/5,
            "Good": 3/5,
            "Very Good": 4/5,
            "Elite": 1.0
        }

        self.selection_map = {
            "Not yet": 1/5,
            "Youth team": 3/5,
            "First team": 1.0,
            "Undetermined" : 0
        }

    # ------------------------------------------------
    # MINUTES SCORE
    # ------------------------------------------------

    def minutes_score(self):

        max_minutes_by_pos = self.df.groupby("Position")["Minutes played"].transform("max")

        self.df["minutes_score"] = (
            self.df["Minutes played"] / max_minutes_by_pos
        ).round(3)

        return self
    
    # ------------------------------------------------
    # MARKET VALUE SCORE
    #-------------------------------------------------

    def market_value_score(self):

        max_value_by_pos = self.df.groupby("Position")["Market_value_eur"].transform("max")

        self.df["market_value_score"] = (
            self.df["Market_value_eur"] / max_value_by_pos
        ).round(3)

        return self
    
    #-------------------------------------------------
    # LEVEL SCORE
    #-------------------------------------------------

    def level_score(self):

        self.df["level_score"] = self.df["Level"].map(self.level_map)

        return self
    
    #--------------------------------------------------
    # AGE GROUP SCORE
    #--------------------------------------------------

    def age_group_score(self):
        age_map = {
            "≤21 (youngs)": 2/5,
            "22-25 (in progression)": 3/5,
            "26-29 (prime)": 5/5,
            "30-33 (experienced)": 4/5,
            "≥34 (last legs)": 1/5
        }

        self.df["age_group_score"] = self.df["Age_group"].map(age_map)

        return self
    
    #--------------------------------------------------
    # PERFORMANCE INDEX
    #--------------------------------------------------

    def performance_index(self):

        self.df["performance_idx"] = (
              0.4 * self.df["level_score"]
            + 0.1 * self.df["age_group_score"]
            + 0.2 * self.df["market_value_score"]
            + 0.3 * self.df["minutes_score"]
        ).round(3)

        return self

    #--------------------------------------------------
    # WORLD CUP INDEX
    # -------------------------------------------------

    def world_cup_index(self):
        
        self.df["selection_score"] = self.df["Leopard_status"].map(self.selection_map)

        self.df["wc_idx"] = (
            0.6 * self.df["performance_idx"]
            + 0.4 * self.df["selection_score"]
        ).round(3)
        return self
    
    #--------------------------------------------------
    # NEXT GEN INDEX
    #--------------------------------------------------

    def next_gen_index(self):
        age_nxt_map = {
            "≤21 (youngs)": 5/5,
            "22-25 (in progression)": 4/5,
            "26-29 (prime)": 3/5,
            "30-33 (experienced)": 2/5,
            "≥34 (last legs)": 1/5
        }

        self.df["age_group_nxt_score"] = self.df["Age_group"].map(age_nxt_map)

        self.df["next_gen_idx"] = (
              0.2 * self.df["level_score"]
            + 0.3 * self.df["age_group_nxt_score"]
            + 0.25 * self.df["market_value_score"]
            + 0.25 * self.df["selection_score"]
        ).round(3)

        return self


    
    #--------------------------------------------------
    # PROCESS
    #--------------------------------------------------

    def process(self):
        (
            self
            .minutes_score()
            .age_group_score()
            .level_score()
            .market_value_score()
            .performance_index()
            .world_cup_index()
            .next_gen_index()
        )
        return self.df