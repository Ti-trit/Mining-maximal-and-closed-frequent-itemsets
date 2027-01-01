"""Clase que gestiona el cálculo de itemsets frecuentes de k = 1 (F1) y k = 2 (F2) y los pares infrecuentes (IF).
Implementa también los métodos de ordenamiento de items usando|IF| y/o el soporte.
"""

from collections import Counter
from itertools import combinations



class frequentItems:
    def __init__(self, vertical_db, min_sup) -> None:
        self.db = vertical_db
        self.min_sup = min_sup

    
    def calculate_f1(self):
        """Calcula 1-itemsets frecuentes."""
        F1 = set()
        for item, tids in self.db.tidsets.items():
            if self.db.get_support(tids) >= self.min_sup:
                F1.add(item)
        return F1


    def calculate_f2_and_IF(self, F1):
        """Calcula las parejas frecuentes (F2) y infrecuentes (IF)."""
        F1_sorted = sorted(F1, key=self.item_sort_key)      

        counts = Counter()
        for items in self.db.transactions.values():
            frequent = [i for i in F1_sorted if i in items]   
            if len(frequent) > 1:
                counts.update(combinations(frequent, 2))      # tuplas

        F2 = set()
        IF = {item: set() for item in F1}
        for item1, item2 in combinations(F1_sorted, 2):       
            if counts[(item1, item2)] >= self.min_sup:
                F2.add(frozenset((item1, item2)))
            else:
                #IF guarda los items individuales
                IF[item1].add(item2)
                IF[item2].add(item1)
        return F2, IF

    def calculate_initial_order(self, F1, IF):
        """Ordena los items por |IF| decreciente y soporte creciente (en caso de empate)
        """
        supports = self.db.get_item_supports()

        return sorted(F1, key=lambda item: (
            -len(IF[item]),
            supports[item],            # en caso de empate
            self.item_sort_key(item),       # y, si persiste, orden natural
        ))
    
    def item_sort_key(self, item):
        """Orden natural de items: numérico si el item es un entero, si no alfabético.
        """
        return (0, int(item), "") if str(item).isdigit() else (1, 0, str(item))

    def sort_combine_set(self, C):
        """Ordena los candidatos por soporte creciente.
        """
        return sorted(C, key=lambda candidate: candidate["support"])
