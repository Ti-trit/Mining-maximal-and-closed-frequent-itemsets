"""
Tranforma un dataset de transacciones horizontal a un formato vertical (item -> tidset).

"""


class VerticalDB:

    def __init__(self, transactions):
        """
        Args:
            transactions: diccionario {tid: set(items)}
        """
        self.transactions = {tid: set(items) for tid, items in transactions.items()}
        self.tidsets = self.build_tidsets()

    def build_tidsets(self):
        """Construye tidsets del primer nivel (raíz)."""
        tidsets = {}
        for tid, items in self.transactions.items():
            for item in items:
                tidsets.setdefault(item, set()).add(tid)
        return tidsets

    def get_support(self, tids):
        """Calcula el soporte de un tidset"""
        return len(tids)

    def intersect_tidsets(self, tids_a, tids_b):
        """Calcula la intersección de dos tidsets"""
        return tids_a & tids_b

    def get_item_supports(self):
        """Devuelve los soportes individuales de todos los items del dataset"""
        return {item: len(tids) for item, tids in self.tidsets.items()}

    def __len__(self):
        """Devuelve el número de transacciones"""
        return len(self.transactions)