"""
Implementación de CHARM para la minería de itemsets frecuentes cerrados del paper
https://doi.org/10.1109/TKDE.2005.60
"""

from collections import defaultdict
from typing import NamedTuple

from diffset import Diffset
from frequent_items import frequentItems


class ITPair(NamedTuple):
    """
    Un nodo se representa por un itemset y su tidset. Se guarda también su función de hash y soporte
    """
    itemset: frozenset
    tids: set
    support: int
    h: int


class Charm:
    def __init__(self, D, min_sup):
        self.db = D
        self.min_sup = min_sup
        self.diff = Diffset(self.db)  
        self.IF = {}  # pares infrecuentes
        self.tid_code = {}  # Asocia cada TID a un entero para calcular el hash

    def f(self, pair):
        """Define el orden de los candidatos por soporte creciente y orden lexicográfico."""
        return (
            pair.support,
            sorted(map(str, pair.itemset))
        )

    
    def run(self):
        """Ejecuta CHARM y devuelve los itemsets frecuentes cerrados con sus soportes."""
        # Los TID pueden ser cadenas, así que se numeran
        self.tid_code = {tid: n for n, tid in enumerate(self.db.transactions, start=1)}

        #obtener F1 y F2

        freq = frequentItems(self.db, self.min_sup)
        F1 = freq.calculate_f1()

        self.F2, self.IF = freq.calculate_f2_and_IF(F1)
        # Calcula el peso de cada item y establece el orden inicial de exploración
        weights = self.pesos(F1, self.F2)
        #ordenar F1 por su peso, en caso de empate se usa su soporte creciente
        items = sorted(
            F1,
            key=lambda x: (weights[x], self.db.get_support(self.db.tidsets[x]), str(x))
        )
        # Construye la clase raíz con los tidsets, soportes y valores hash
        P_class = [
            ITPair(
                frozenset([x]), self.db.tidsets[x],
                self.db.get_support(self.db.tidsets[x]), self.h(self.db.tidsets[x])
            )
            for x in items
        ]

        # Inicializa la tabla hash donde se almacenarán los itemsets cerrados
        C = defaultdict(list)
        self.charm_extend(P_class, C)

        
        return {
            itemset: support
            for bucket in C.values()
            for itemset, support in bucket
        }

    def pesos(self, F1, F2):
        """Calcula el peso de cada item como la suma de los soportes de sus parejas frecuentes."""
        weights = {item: 0 for item in F1}

        for x, y in F2:
            support = self.db.get_support(
                self.db.intersect_tidsets(self.db.tidsets[x], self.db.tidsets[y])
            )
            weights[x] += support
            weights[y] += support

        return weights

    # El prefijo P va incluido en el itemset de cada miembro de [P],
    # así que li.itemset ya es P ∪ li
    def charm_extend(self, P_class, C):
        """Extiende recursivamente las clases de equivalencia para obtener los itemsets cerrados."""
        i = 0
        while i < len(P_class):              
            li = P_class[i]
            Pi = set(li.itemset)             # Pi = P ∪ li
            Pi_class = []                    # Inicializa la clase de equivalencia  [Pi] = ∅

            j = i + 1
            while j < len(P_class):          # examina los elementos posteriores lj con j > i
                lj = P_class[j]
                

                # si el par es infrecuente, no se intersecta
                if self.par_infrecuente(li, lj):
                    j += 1
                    continue
                
                # X = lj, Y = diffset de PXiXj
                X = lj.itemset
                if len(li.itemset) == 1:   # raíz: d = t(Xi) - t(Xj)
                    Y = self.diff.combine_diffsets(li.tids, lj.tids)
                else:                      # resto: d = d(Xj) - d(Xi)
                    Y = self.diff.combine_diffsets(lj.tids, li.tids)

                #soporte del nuevo candidato a partir del diffset
                support = self.diff.calculate_support(li.support, Y)

                
                self.charm_property(
                    ITPair(X, Y, support, None), li, lj, Pi, Pi_class, P_class
                )

                # Si se ha eliminado lj, el siguiente ya está en la posición j
                if j < len(P_class) and P_class[j] is lj:
                    j += 1

            # Las propiedades 1 y 2 pueden haber ampliado Pi después de
            # crear algún hijo, así que el prefijo se añade al final
            prefix = frozenset(Pi)
            Pi_class = [
                child._replace(itemset=prefix | child.itemset)
                for child in Pi_class
            ]

            # Pi está subsumido por otro itemset?
            self.subsumption_check(C, li._replace(itemset=prefix))
            
            self.charm_extend(Pi_class, C)

            del Pi_class                     
            i += 1

    def par_infrecuente(self, li, lj):
        """
        Comprueba si una pareja de items de la raíz es infrecuente.
        """
        # Solo se aplica en la raíz
        if len(li.itemset) != 1:
            return False

        x, = li.itemset
        y, = lj.itemset
        return y in self.IF[x]

    
    def charm_property(self, XY, li, lj, Pi, Pi_class, P_class):
        """Aplica las cuatro propiedades de CHARM para actualizar las clases de equivalencia."""
        if XY.support >= self.min_sup:                       
            #  Las propiedades se deducen sin comparar conjuntos
            i_en_j = not XY.tids                 # t(Xi) ⊆ t(Xj)
            j_en_i = XY.support == lj.support    # t(Xj) ⊆ t(Xi)

            if i_en_j and j_en_i:                            #  propiedad 1
                P_class.remove(lj)                           
                Pi.update(lj.itemset)                        
            elif i_en_j:                                     #  propiedad 2
                Pi.update(lj.itemset)                        
            else:
                # Une propiedades 3 y 4
                if j_en_i:                                   # propiedad 3
                    P_class.remove(lj)                        
                # Calcula su hash a partir del hash del prefijo y su diffset
                Pi_class.append(XY._replace(h=li.h - self.h(XY.tids)))
                Pi_class.sort(key=self.f)                    #ordenar por soporte

    
    def h(self, tidset):
        """Calcula el hash como la suma de los TID del conjunto."""
        return sum(self.tid_code[tid] for tid in tidset)

    def subsumption_check(self, C, P):
        # Busca únicamente en la celda correspondiente al hash de P
        bucket = C[P.h]                               

        for itemset, support in bucket:               
            # Un itemset subsume a P si lo contiene y tiene el mismo soporte
            if support == P.support and P.itemset <= itemset:
                return                                

        bucket.append((P.itemset, P.support))         