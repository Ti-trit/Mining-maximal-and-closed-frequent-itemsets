"""
Carga un fichero y lo convierte en un diccionario {tid: set(items)}.

Formatos admitidos:
  - horizontal: CSV con cabecera TID,transaction    ej: 1,"A,B,C"
  - FIMI (Frequent Itemset Mining Implementations): una transacción por línea  ej: 1 3 9 13
                
"""

import csv


class Data:

    def __init__(self, filepath):
        self.filepath = filepath
        self.transactions= self.parse_horizontal() if self.is_horizontal() else self.parse_fimi()
        

    def open_file(self):
        """Abre el fichero eliminando posibles marcas BOM."""
        return open(self.filepath, "r", encoding="utf-8-sig", newline="")

    def is_horizontal(self):
        """Determina si un file csv es horizontal de acuerdo con la cabecera (TID, transaction)"""
        with self.open_file() as file:
            reader= csv.reader(file, skipinitialspace=True)
            first_row= next(reader, [])

        if len(first_row)!=2:
            return False

        return  [value.strip().lower() for value in first_row] == ["tid", "transaction"]

    def parse_horizontal(self):
        """Carga las transacciones desde un CSV horizontal."""
        with self.open_file() as file:
            reader = csv.reader(file, skipinitialspace=True)
            #Omitir la cabecera
            next(reader)  

            return {
                #eliminar espacios innecesarios entre items
                int(tid): {item.strip() for item in items.split(",") if item.strip()}
                for tid, items in filter(None, reader)
            }
        
    
    def parse_fimi(self):
        """Carga las transacciones desde un fichero en formato FIMI."""
        with self.open_file() as file:
            return {
                tid: set(line.split())
                for tid, line in enumerate(file, start=1)
                if line.strip()
            }