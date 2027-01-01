"""
Generación de candidatos mediante FI-combine y propagación de diffsets.
"""


class Diffset:
    def __init__(self, vertical_db):
        self.db = vertical_db

    def calculate_support(self, prefix_support, diffset):
        """Calcula el soporte a partir del diffset."""
        return prefix_support - len(diffset)

   
    def build_initial_diffsets(self, initial_order):
        """Crea los candidatos iniciales con sus tidsets y soportes.
        """
        candidates = []
        for item in initial_order:
            tidset = self.db.tidsets[item]
            candidates.append({
                "item": item,
                "tidset": tidset,
                "support": self.db.get_support(tidset),
            })
        return candidates

    def combine_diffsets(self, diffset_y, diffset_x):
        """Combina dos diffsets que comparten prefijo ``d(y') = d(y) - d(x)``."""
        return diffset_y - diffset_x

  
    def build_candidate_diffsets(
        self, selected_candidate, later_candidates, min_sup, level, F2
    ):
        """Genera los candidatos del siguiente nivel mediante FI-combine.

        Args:
            selected_candidate: candidato ``x`` (representa ``I_{l+1}``).
            later_candidates: candidatos de ``P_{l+1}`` (los que siguen a ``x``).
            min_sup: soporte mínimo absoluto.
            level: nivel ``l`` de ``I_l``; en el nivel 0 los candidatos guardan
                tidsets, en los demás diffsets.
            F2: pares frecuentes 

        Returns:
            El nuevo combine set ``C_{l+1}``.
        """
        new_candidates = []
        x_item = selected_candidate["item"]

        for candidate in later_candidates:
            if level == 0:
                #tidsets
                if frozenset((x_item, candidate["item"])) not in F2:
                    continue
                # d(y') = t(I_{l+1}) - t(y)
                new_diffset = selected_candidate["tidset"] - candidate["tidset"]
            else:
                #diffsets
                # d(y') = d(y) - d(I_{l+1})
                new_diffset = self.combine_diffsets(
                    candidate["diffset"], selected_candidate["diffset"]
                )

            support = self.calculate_support(selected_candidate["support"], new_diffset)
            
            if support>= min_sup:
                new_candidates.append({
                    "item": candidate["item"],
                    "diffset": new_diffset,
                    "support": support,
                })

        return new_candidates
