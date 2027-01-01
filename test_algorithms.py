"""
Comparación de GenMax y CHARM con implementaciones de referencia
de scikit-mine.

Ejecución:
    python test_itemsets.py genmax
    python test_itemsets.py charm
"""

import argparse
import unittest
from pathlib import Path

from data_loader import Data
from vertical_db import VerticalDB
from genmax import GenMax
from charm import Charm
from datetime import datetime
from skmine.itemsets.lcm import LCM, LCMMax


# Implementaciones propias y de referencia
ALGORITHMS = {
    "genmax": GenMax,
    "charm": Charm
}

REFERENCES = {
    "genmax": LCMMax,
    "charm": LCM
}

# Configuración de los datasets
DATASETS_DIR = Path(__file__).resolve().parent / "datasets"

MIN_SUP_BY_DATASET = {
    "mushroom.dat": 100,
    "chess.dat": 1598
}

DEFAULT_MIN_SUP = 2

SUPPORTED_EXTENSIONS = {".dat", ".csv"}


class ItemsetTest(unittest.TestCase):
    """Compara un algoritmo propio con su implementación de referencia."""

    def test_datasets(self):
        algorithm_name = self.algorithm_name

        algorithm_class = ALGORITHMS[algorithm_name]
        reference_class = REFERENCES[algorithm_name]

        datasets = sorted(
            file for file in DATASETS_DIR.iterdir()
            if file.is_file()
            and file.suffix.lower() in SUPPORTED_EXTENSIONS
        )

        self.assertTrue(
            datasets,
            f"No se han encontrado datasets en {DATASETS_DIR}."
        )

        for filepath in datasets:
            with self.subTest(dataset=filepath.name):
                
                min_sup = MIN_SUP_BY_DATASET.get(
                    filepath.name, DEFAULT_MIN_SUP
                )

                # Cargar las transacciones
                transactions = Data(str(filepath)).transactions

                self.assertGreaterEqual(
                    len(transactions),
                    min_sup,
                    msg=f"Soporte mínimo inválido para {filepath.name}."
                )
                print("\n-----------------------------------------\nDataset : ", filepath.name)
                print("min support: ", min_sup)


                # Ejecutar la implementación propia
                vertical_db = VerticalDB(transactions)
                algorithm = algorithm_class(vertical_db, min_sup)
                #timer
                start= datetime.now()
                own_results = algorithm.run()
                end= datetime.now()

                total_own= (end-start).total_seconds()
                own_itemsets = (
                    set(own_results.keys())
                    if isinstance(own_results, dict)
                    else set(own_results)
                )
                print(f"Total time(seconds)  {algorithm_class.__name__} {total_own}" )
                #se convierten en frozentset para no depender del orden de los items de un itemset
                #los frozensets se guardan en un set para no depender de su orden de inserción
                own_itemsets = {
                    frozenset(itemset) for itemset in own_itemsets
                }


                # Ejecutar la implementación de referencia
                reference = reference_class(min_supp=min_sup)
                start=datetime.now()
                reference_results = reference.fit_transform(
                    list(transactions.values())
                )
                end= datetime.now()
                total_reference= (end-start).total_seconds()
                print(f"Total time(seconds)  {reference_class.__name__} {total_reference}\n-----------------------------------------" )
                reference_itemsets = {
                    frozenset(itemset)
                    for itemset in reference_results["itemset"]
                }

                # Comparar los resultados
                self.assertEqual(
                    own_itemsets,
                    reference_itemsets,
                    msg=(
                        f"Resultados diferentes para {filepath.name}.\n"
                        f"Solo en {algorithm_name}: "
                        f"{own_itemsets - reference_itemsets}\n"
                        f"Solo en la referencia: "
                        f"{reference_itemsets - own_itemsets}"
                    )
                )
                
                
                


def main():
    parser = argparse.ArgumentParser(
        description="Comparación de GenMax y CHARM."
    )

    parser.add_argument(
        "algorithm",
        choices=ALGORITHMS,
        help="Algoritmo que se desea comprobar."
    )

    args = parser.parse_args()

    # Asociar el algoritmo seleccionado a la clase de prueba.
    ItemsetTest.algorithm_name = args.algorithm

    suite = unittest.TestLoader().loadTestsFromTestCase(ItemsetTest)
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    # Devolver un código de salida distinto de cero si falla alguna prueba.
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())