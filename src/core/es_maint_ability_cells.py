"""Cellules dont le patch des noms de talents es-maint est seul propriétaire."""

TABLE = 0xA36398
STRIDE = 17
END = TABLE + 293 * STRIDE
DEDICATED_OFFSETS = frozenset(range(TABLE, END))

# Contrat d'expansion FD17 à FD1B dans la police 2, hors terminateur.
NAME_MAX_BYTES = STRIDE - 1
NAME_BUDGET_PX = 91
FONT_WIDTHS = 0x207300
