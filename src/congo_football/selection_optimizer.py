import pandas as pd


class MySelection:
    def __init__(self, df_index: pd.DataFrame):

        self.df = df_index.copy()
        self.df_wcidx = self.df.sort_values(by=["Position", "wc_idx"], ascending=[True, False])
        self.df_ngidx = self.df.sort_values(by=["Position", "next_gen_idx"], ascending=[True, False])

        self.leopards_world_cup = pd.DataFrame()
        self.leopards_next_world_cup = pd.DataFrame()
        self.new_profiles_for_leopards = pd.DataFrame()

    #--------------------------------------------
    # SELECTION OF 28 LEOPARDS
    #--------------------------------------------

    def my_leopards_selection(self, df_idx):
        positions_needed = {
        "GK": 4,
        "CB": 5,
        "RB": 2,
        "LB": 2,
        "CM": 5,
        "MO": 2,
        "W": 4,
        "ST": 4
        }

        
        player_positions = {}
        for pos, n in positions_needed.items():
            player_positions[pos] = df_idx[df_idx["Position"] == pos].head(n)
        
        leopards_28 = pd.concat(
            player_positions.values(),
            ignore_index=True
        )
        return leopards_28
    
    #-------------------------------------------
    # LEOPARDS TO 2026 FIFA WORLD CUP
    #-------------------------------------------

    def leopards_to_world_cup(self):
        self.leopards_world_cup = self.my_leopards_selection(self.df_wcidx)
        return self.leopards_world_cup
    
    #-------------------------------------------
    # LEOPARDS TO 2030 FIFA WORLD CUP
    #-------------------------------------------

    def leopards_to_next_world_cup(self):
        self.leopards_next_world_cup  = self.my_leopards_selection(self.df_ngidx)
        return self.leopards_next_world_cup 
    
    #----------------------------------------------
    # NEW PROFILES FOR THE FUTURE OF THE LEOPARDS
    #----------------------------------------------

    def new_profiles(self):
        df_new_profiles = self.df_ngidx[self.df_ngidx["Leopard_status"] != "First team"]
        self.new_profiles_for_leopards = self.my_leopards_selection(df_new_profiles)
        return self.new_profiles_for_leopards


