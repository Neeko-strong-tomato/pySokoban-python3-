import os
from levels import level_parser

class Level:
    def __init__(self, level_set, level):
        """
        Initialise un Level en chargeant le fichier via level_parser.parse_level_file.
        level_set: dossier (ex: 'original'), level: number ou 'levelX'
        """
        base = os.path.join(os.path.dirname(__file__), "levels")
        path = level_parser.level_path(base, level_set, level)
        # si le fichier n'existe pas, essayer sans "level" préfixe
        if not os.path.exists(path):
            # essayer le nom direct
            alt = os.path.join(base, level_set, str(level))
            if os.path.exists(alt):
                path = alt
        # parse
        matrix, meta = level_parser.parse_level_file(path)
        # stocker sous attributs attendus par le reste du code
        self._matrix = matrix
        self.metadata = meta

    def get_matrix(self):
        return self._matrix

    def getMetadata(self):
        # compat anciens noms
        return self.get_metadata()

    def get_metadata(self):
        return self.metadata