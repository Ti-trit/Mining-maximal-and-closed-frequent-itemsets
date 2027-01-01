"""
Implementación de GenMax para la minería de itemsets 
frecuentes maximales del paper https://doi.org/10.1007/s10618-005-0002-x

"""

import sys

from diffset import Diffset
from frequent_items import frequentItems


class GenMax:
    

    def __init__(self, vertical_db, min_sup):
        """Inicializa el algoritmo con el dataset de transacciones vertial y el soporte mínimo"""
        self.min_sup = min_sup
        self.freqI = frequentItems(vertical_db=vertical_db, min_sup=min_sup)
        self.diff = Diffset(vertical_db)

    def run(self):
        """Devuelve el conjunto de itemsets maximales """
        self.mfi = set()

        F1 = self.freqI.calculate_f1()                              
        self.F2, IF = self.freqI.calculate_f2_and_IF(F1)            
        #ordenar los items
        initial_order = self.freqI.calculate_initial_order(F1, IF)  
        #obtener los diffsets del primer nivel
        initial_candidates = self.diff.build_initial_diffsets(initial_order)
        #inicialización del check_status
        self.check_status = False #no hay maximales aún para comprobar 

        # Extender el límite de recursión en caso de datasets densos
        sys.setrecursionlimit(max(sys.getrecursionlimit(), len(F1) + 1000))

        self.mfi = self.LMFI_backtrack([], initial_candidates, set(), 0)
        return self.mfi

   
    def calculate_p(self, ordered_items, lmfi):
        """Calcula la posición ``p`` (1-indexada) a partir de los maximales locales.
        """
        n = len(ordered_items)
        p = 0
        for maximal in lmfi:
            p_m = n + 1
            #busca el primer item que no está contenido en maximal 
            for j, item in enumerate(ordered_items, start=1):
                if item not in maximal:
                    p_m = j
                    break
            if p_m > p:
                p = p_m
                if p == n + 1:
                    #hay un maximal que lo contiene 
                    break
        return p

    def LMFI_backtrack(self, L_l, C_l, LMFI_l, level):
        """
        Método de búsqueda recursiva para obtener los maximales.
        """
        for i, selected in enumerate(C_l):                          
            x = selected["item"]
            L_new = L_l + [x]                                       # I_{l+1}
            later_candidates = C_l[i + 1:]                          # P_{l+1}

            # Secuencia sobre la que se calcula p: I_{l+1} seguido de P_{l+1}
            ordered_items = L_new + [c["item"] for c in later_candidates]

            p = None
            if self.check_status:
                p = self.calculate_p(ordered_items, LMFI_l)
                # ¿I_{l+1} ∪ P_{l+1} tiene un superconjunto en LMFI_l?
                if p == len(ordered_items) + 1:
                    #Sí, se poda la rama
                    return LMFI_l          
            #candidatos del siguiente nivel
            C_new = self.diff.build_candidate_diffsets(
                selected, later_candidates, self.min_sup, level, self.F2
            )

            new_itemset = frozenset(L_new)

            if not C_new:                                           # nodo hoja
                if p is None:               # flag a False: p no se calculó antes
                    p = self.calculate_p(L_new, LMFI_l)
                # maximal si no tiene superconjunto (|I_{l+1}| >= p)
                if len(L_new) >= p:
                    LMFI_l.add(new_itemset)
                self.check_status = True    # el MFI pudo cambiar
            else:
                C_new = self.freqI.sort_combine_set(C_new)          # orden por soporte creciente
                # El flag vale False antes de cada llamada recursiva
                self.check_status = False

                #LMFI local del siguiente nivel, que conserva únicamente los maximales que contienen x
                LMFI_new = {m for m in LMFI_l if x in m}
                LMFI_new = self.LMFI_backtrack(L_new, C_new, LMFI_new, level + 1)
                # añadir a LMFI_l los maximales nuevos del subárbol
                LMFI_l.update(LMFI_new)

        return LMFI_l