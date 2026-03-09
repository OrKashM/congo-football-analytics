import pandas as pd
import matplotlib.pyplot  as plt
from mplsoccer import Pitch
from pathlib import Path


class MySystemOptimizer:
    def __init__(self, df_selection: pd.DataFrame):

        self.df = df_selection.copy()

        self.df_pidx = self.df.sort_values(by=["Position", "performance_idx"], ascending=[True, False])

        self.systems_possible = {
        "4-3-3": {"GK":1, "CB":2, "LB":1, "RB":1, "CM":3, "W":2, "ST":1},
        "4-2-3-1": {"GK":1, "CB":2, "LB":1, "RB":1, "CM":2, "MO":1, "W":2, "ST":1},
        "3-5-2": {"GK":1, "CB":3, "CM":3, "W":2, "ST":2},
        "5-3-2": {"GK":1, "CB":3, "LB":1, "RB":1, "CM":3, "ST":2},
        "4-4-2": {"GK":1, "CB":2, "LB":1, "RB":1, "CM":4, "ST":2},
        "4-4-2 los": {"GK":1, "CB":2, "LB":1, "RB":1, "CM":3, "MO":1, "ST":2},
        "4-4-2 off": {"GK":1, "CB":2, "LB":1, "RB":1, "CM":2, "W":2, "ST":2},
        "5-2-3": {"GK":1, "CB":3, "LB":1, "RB":1, "CM":2, "W":2, "ST":1}
        }

        self.best_systems = {}

        self.best_xi = {}

    #----------------------------------------------
    # SYSTEM SCORE BY MAX
    #----------------------------------------------

    def system_score_max(self, system_choosed):
        total_score = 0
        total_players = 0

        for position, n in system_choosed.items():

            best_players = (
                self.df_pidx[self.df_pidx["Position"] == position]
                .head(n)
            )

            total_score += best_players["performance_idx"].sum()

            # meilleure performance pour ce poste
            best_perf = best_players["performance_idx"].max()

            total_players += n * best_perf

        return total_score / total_players
    
    #------------------------------------------------
    # SYSTEM SCORE BY TOTAL
    #------------------------------------------------

    def system_score_total(self, system_choosed):
        total_score = 0
        total_players = self.df_pidx["performance_idx"].sum()

        for position, n in system_choosed.items():

            best_players = (
                self.df_pidx[self.df_pidx["Position"] == position]
                .head(n)
            )

            total_score += best_players["performance_idx"].sum()

        return total_score / (total_players-total_score)
    
    #------------------------------------------------
    # SYSTEM SCORE BEST XI
    #------------------------------------------------

    def system_score_best_xi(self, system_choosed):
        total_score = 0
        pidx_xi = self.df.sort_values(by=[ "performance_idx"], ascending=[False]).head(11)
        total_players = pidx_xi["performance_idx"].sum()


        for position, n in system_choosed.items():

            best_players = (
                self.df_pidx[self.df_pidx["Position"] == position]
                .head(n)
            )

            total_score += best_players["performance_idx"].sum()

        return total_score / total_players

    
    #------------------------------------------------
    # BEST TACTITAL SYSTEM
    #------------------------------------------------

    def best_tactical_system(self, system_score_name: str):
        if system_score_name == "max":
            name_score = "System score by max"
            system_scores = {
            name: self.system_score_max(system)
            for name, system in self.systems_possible.items()
            }
            grid_length = (0.90, 0.99)

        if system_score_name == "total":
            name_score = "System score by total"
            system_scores = {
            name: self.system_score_total(system)
            for name, system in self.systems_possible.items()
            }
            grid_length = (0.7, 0.85)
        
        if system_score_name == "best":
            name_score = "System score by Best XI"
            system_scores = {
            name: self.system_score_best_xi(system)
            for name, system in self.systems_possible.items()
            }
            grid_length = (0.93, 1)

        system_scores_df = (
            pd.DataFrame.from_dict(system_scores, orient="index", columns=["System score"])
            .sort_values("System score", ascending=False)
            )
        
        plt.figure(figsize=(8,5))

        plt.bar(system_scores_df.index, system_scores_df["System score"])
        plt.ylim(grid_length)
        plt.xlabel("Formation")
        plt.ylabel("Compatibility score")
        plt.title(f"Best tactical system for selected players using {name_score}")

        plt.xticks(rotation=45)

        plt.show()

        #------------------------------------------------
    # STARTING XI FOR BEST SYSTEMS
    #------------------------------------------------

    def starting_xi(self, system_score_name: str):

        # choisir la fonction de score
        if system_score_name == "max":
            score_function = self.system_score_max

        elif system_score_name == "total":
            score_function = self.system_score_total

        elif system_score_name == "best":
            score_function = self.system_score_best_xi

        else:
            raise ValueError("system_score_name must be 'max', 'total', or 'best'")

        # calculer les scores des systèmes
        system_scores = {
            name: score_function(system)
            for name, system in self.systems_possible.items()
        }

        # sélectionner les 3 meilleurs systèmes
        top3 = sorted(system_scores.items(), key=lambda x: x[1], reverse=True)[:3]

        self.best_systems = {name: self.systems_possible[name] for name, _ in top3}

        # dictionnaire contenant les XI
        all_xi = {}

        for name, system in self.best_systems.items():

            lineup = []

            for position, n in system.items():

                best_players = (
                    self.df_pidx[self.df_pidx["Position"] == position]
                    .head(n)
                )

                lineup.append(best_players)

            xi = pd.concat(lineup).reset_index(drop=True)

            all_xi[name] = xi

        self.best_xi = all_xi

        # affichage
        """for name, xi in all_xi.items():

            print("The TOP 3 lineups with this system score are :\n ")

            print(f"\n===== System {name} =====")

            print(
                xi[["firstname", "lastname", "Position", "performance_idx"]]
            )"""
    

    #-------------------------------------------------
    # PROCESS
    #-------------------------------------------------

    def process(self, system_score_name : str):
        self.best_tactical_system(system_score_name)
        self.starting_xi(system_score_name) 

    
    #--------------------------------------------------
    # PITCH PRESENTATION
    #--------------------------------------------------

    def plot_starting_xi(self):

        formation_coords = {

            "4-3-3": [
                (5,40),

                (20,30),(20,50),
        
                (20,10),(20,70),
        
                (45,20),(45,40),(45,60),
        
                (70,15),(70,65),

                (80,40)
                         
            ],
        
            "4-2-3-1": [
                (5,40),

                (20,30),(20,50),
        
                (20,10),(20,70),
        
                (40,30),(40,50),

                (60,40),
        
                (60,20),(60,60),
        
                (80,40)
            ],
        
            "3-5-2": [
                (5,40),
        
                (20,20),(20,40),(20,60),
        
                (45,10),(45,30),(45,50),(45,70),
        
                (75,30),(75,50)
            ],
        
            "5-3-2": [
                (5,40),

                (20,25),(20,40),(20,55),
        
                (20,10),(20,70),
        
                (45,25),(45,40),(45,55),
        
                (75,30),(75,50)
            ],
        
            "4-4-2": [
                (5,40),

                (20,30),(20,50),
        
                (20,10),(20,70),
        
                (45,10),(45,30),(45,50),(45,70),
        
                (75,30),(75,50)
            ],
        
            "4-4-2 los": [
                (5,40),

                (20,30),(20,50),
        
                (20,10),(20,70),
        
                (45,30),(35,40),(45,50),
        
                (60,40),
        
                (80,30),(80,50)
            ],
        
            "4-4-2 off": [
                (5,40),

                (20,30),(20,50),
        
                (20,10),(20,70),
        
                (40,30),(40,50),
        
                (60,10),(60,70),
        
                (80,30),(80,50)
            ],
        
            "5-2-3": [
                (5,40),
        
                (20,25),(20,40),(20,55),
        
                (20,10),(20,70),
        
                (45,30),(45,50),
        
                (75,15),(75,65),
                
                (80,40)
            ]
        }

        FIGURES = Path("../figures")
        FIGURES.mkdir(exist_ok=True)

        pitch = Pitch(pitch_color="grass", line_color="white")

        for system_name, xi in self.best_xi.items():

            fig, ax = pitch.draw(figsize=(10,7))

            # positions basiques
            coords = formation_coords[system_name]

            for (_, row), (x,y) in zip(xi.iterrows(), coords):

                ax.scatter(x, y, s=500, color="red", edgecolor="black")

                label = f"{row['lastname']}\n{row['performance_idx'] * 10:.2f}"

                ax.text(
                    x,
                    y,
                    label,
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=9
                )

            ax.set_title(f"Starting XI - {system_name}")
            safe_name = system_name.replace(" ", "_")
            fig.savefig(
                FIGURES / f"bestXI_{safe_name}.png",
                dpi=300,
                bbox_inches="tight")

            #plt.show()
            plt.close(fig)