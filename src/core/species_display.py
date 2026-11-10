"""Table d'affichage parallèle et trampolines Thumb, sans modifier les surnoms."""
from __future__ import annotations

import hashlib
import struct
from dataclasses import dataclass

from src.core.text_reinserter import FreeSpaceAllocator

BASE = 0x166A98C
COUNT = 1294
STRIDE = 11
MAGIC = b'ES_SPECIES_V1\x00\x00\x00'
SIZE = 0x8400
TABLE = 0x2000
STRINGS = 0x4000
CAPACITY = 13
ROM = 0x08000000


class Thumb:
    """Assemble les seules instructions ARM7 nécessaires avec pools vérifiés."""

    def __init__(self, address: int):
        self.address = address
        self.code = bytearray()
        self.literals: list[tuple[int, int, int]] = []
        self.labels: dict[str, int] = {}
        self.branches: list[tuple[int, int, str]] = []

    def emit(self, *words: int) -> None:
        for word in words:
            self.code += struct.pack('<H', word)

    def literal(self, reg: int, value: int) -> None:
        self.literals.append((len(self.code), reg, value))
        self.emit(0)

    def mark(self, name: str) -> None:
        self.labels[name] = len(self.code)

    def branch(self, opcode: int, label: str) -> None:
        self.branches.append((len(self.code), opcode, label))
        self.emit(0)

    def finish(self) -> bytes:
        while (self.address + len(self.code)) % 4:
            self.emit(0x46C0)
        for pos, reg, value in self.literals:
            distance = self.address + len(self.code) - ((self.address + pos + 4) & ~3)
            if not 0 <= distance <= 1020 or distance % 4:
                raise ValueError('Pool Thumb hors portée')
            struct.pack_into('<H', self.code, pos, 0x4800 | reg << 8 | distance // 4)
            self.code += struct.pack('<I', value)
        for pos, opcode, label in self.branches:
            distance = self.labels[label] - pos - 4
            unconditional = opcode == 0xE000
            limit = 2048 if unconditional else 256
            mask = 0x7FF if unconditional else 0xFF
            if distance % 2 or not -limit <= distance <= limit - 2:
                raise ValueError('Branche Thumb hors portée')
            struct.pack_into('<H', self.code, pos, opcode | (distance // 2 & mask))
        return bytes(self.code)


@dataclass(frozen=True)
class Hook:
    """Site prouvé, registre temporaire détruit et reprise hors préimage."""

    address: int
    preimage: str
    scratch: int
    kind: str
    continuation: int = 0

    @property
    def end(self) -> int:
        return self.continuation or self.address + len(bytes.fromhex(self.preimage))


HOOKS = (
    Hook(0x104DF6, '0b2142464a431c495218', 1, 'dex_r8'),
    Hook(0x105EF6, '0b214a43394952180095', 1, 'dex_r2'),
    Hook(0x10647E, '0b21079b1a1c4a438a495218', 1, 'dex_stack'),
    Hook(0x11AC48, '0b204246424314481218', 0, 'dex_r8'),
    Hook(0x6BCAA, '0b21414305480918101c', 1, 'dialog_r2'),
    Hook(0x6BCF2, '0b21414306480918201c', 1, 'dialog_r4'),
    Hook(0x93E20, '0b20414319480918', 0, 'pc'),
    Hook(0x136FC8, '284fc91902910221', 7, 'summary'),
    # Inclut le calcul de l'ID, jamais l'entrée du case suivant à 0xD85B2.
    Hook(0xD85A4, '807800020143301c68f710fd7de0', 0, 'battle', 0xD86AE),
    Hook(0x1035AC, '0b21484303494018', 1, 'list'),
    Hook(0x103652, '0b214843104940181060', 1, 'list_store'),
    Hook(0x1036F2, '0b214843104940181060', 1, 'list_store'),
    Hook(0x10378A, '0b214843104940181060', 1, 'list_store'),
    Hook(0x103826, '0b214843104940181060', 1, 'list_store'),
    Hook(0x1038B8, '0b21484303494018', 1, 'list'),
    Hook(0x165C160, '0b2213004343374a9b18', 2, 'cfru_list'),
    Hook(0x165C1E6, '13007b43164a36049b18360c', 2, 'cfru_list_r7'),
    # Copies d'espèces explicites dans gStringVar1/2 (32/20 octets).
    Hook(0xA08E4, '05480b216143054a8918', 2, 'var1_r4'),
    Hook(0xCB0F6, '0b21414309480918201c', 1, 'dialog_r4'),
    Hook(0xCDEE0, '0b2152464a43111c724a8918', 1, 'copy_r10'),
    Hook(0xCE570, '50480b216943504a8918', 2, 'var2_r5'),
    Hook(0x119420, '0b2141430c480918', 1, 'copy_r0'),
    # Buffer de pile 32 octets ; suffixe ultérieur borné à 15 octets.
    Hook(0x9F4FE, '0b2041431748091803a8', 0, 'stackcopy_r1'),
    # Placeholder par pointeur ; l'autre branche copie un surnom et reste intacte.
    Hook(0x113EE8, '0b20211c414303480918', 0, 'copy_r4'),
    # Lecteurs CFRU indirects via le descripteur ROM 0x08000144.
    Hook(0x9D6086, '0b231e007e43b54b1b68f618', 3, 'display_r7'),
    Hook(0x9D5984, '190041430c4b0d4d1b680400c918', 1, 'copy_r0_unown'),
    Hook(0x1ED81F0, '210071430b4f3b68c918', 1, 'trade_first'),
    Hook(0x1ED8204, '2b8a190061433c68019b0919', 1, 'trade_second'),
    Hook(0x1ED826A, '1d3a110059430b4b1b680b48c918', 1, 'var2_r3'),
    Hook(0xA08590, '11005943074b1b686868c918', 1, 'ptrdest_r3'),
    Hook(0xA085FA, '0b2319006143084b1c6868680919', 1, 'ptrdest_r4'),
    # Le case espèce rejoint directement StringCopy, sans le case attaque.
    Hook(0x1ECC1FE, '0b22638811005943224bf2e7', 1, 'var2_record', 0x1ECC1F6),
    # Noms de liste dans des cellules RAM de 22 octets (0xA0FC9E).
    Hook(0xA0FCB6, '0b23190069435d4b1b68c918', 3, 'copy_r5'),
    # Affichage CFRU : nom+genre dans une frame locale, aucun paquet liaison.
    Hook(0x9F2AA0, 'af3b19006943384b1b68c918', 3, 'copy_r5'),
    # Cinq buffers distincts : préfixe « Team » et espace (5), espèce (12), FF.
    Hook(0x1EB7290, '0b21300061430f4b1c680f4b0919', 1, 'team_r4'),
    # Ligne RAM de 40 octets : nombre <=3, séparateur <=3, espèce <=12, FF.
    Hook(0x1EBF6A8, '0b2368891c00444338682418', 3, 'record_r5'),
    # Buffers liaison de 11 octets intacts ; seuls leurs pointeurs visuels changent.
    Hook(0x11B056, '2006000e291c21f026fe', 0, 'link_placeholders'),
)


def redirect(hook: Hook, target: int) -> bytes:
    """Saute sans BL ni modification de LR, alignement littéral explicite."""
    emitter = Thumb(hook.address)
    emitter.literal(hook.scratch, ROM + target + 1)
    emitter.emit(0x4700 | hook.scratch << 3)
    result = emitter.finish()
    size = len(bytes.fromhex(hook.preimage))
    if len(result) > size:
        raise ValueError('Site Thumb trop court')
    return result + b'\xc0\x46' * ((size - len(result)) // 2)


def stub(hook: Hook, address: int, table: int) -> bytes:
    """Résout un ID borné ; restaure registres, pile et LR avant la reprise."""
    t = Thumb(address)
    t.emit(0xB5FF)  # push {r0-r7,lr}, 36 octets
    kind = hook.kind
    if kind == 'dex_r8':
        t.emit(0x4640)  # r0=r8
    elif kind == 'dex_r2':
        t.emit(0x4610)
    elif kind == 'dex_stack':
        t.emit(0x9810)  # ancien sp+0x1c = sp+0x40
    elif kind == 'pc':
        t.emit(0x4608)
    elif kind in ('copy_r4', 'var1_r4', 'ptrdest_r4', 'team_r4'):
        t.emit(0x4620)
    elif kind == 'copy_r10':
        t.emit(0x4650)
    elif kind in ('var2_r5', 'copy_r5'):
        t.emit(0x4628)
    elif kind == 'var2_record':
        t.emit(0x8860)
    elif kind == 'record_r5':
        t.emit(0x8968)
    elif kind in ('var2_r3', 'ptrdest_r3'):
        t.emit(0x4618)
    elif kind == 'display_r7':
        t.emit(0x4638)
    elif kind == 'stackcopy_r1':
        t.emit(0x4608)
    elif kind == 'trade_first':
        t.emit(0x4630)
        t.literal(3, 0x08000144)
        t.emit(0x9307)
    elif kind == 'trade_second':
        t.emit(0x8A28, 0x9B0A, 0x9303)  # ID [r5+16], ancien sp+4 vers r3
    elif kind == 'copy_r0_unown':
        t.emit(0x9004)
        t.literal(3, 0x02021CD0)
        t.emit(0x9305)
    elif kind == 'link_placeholders':
        t.emit(0x2C01)
        t.branch(0xD000, 'link_first')
        t.emit(0x2C03)
        t.branch(0xD000, 'link_second')
        t.emit(0x4628)  # nombres : buffer original r5, aucune résolution d'espèce
        t.branch(0xE000, 'link_store')
        t.mark('link_first')
        t.literal(3, 0x0203B076)
        t.emit(0x8818)
        t.branch(0xE000, 'lookup')
        t.mark('link_second')
        t.emit(0x4640)
    elif kind == 'cfru_list_r7':
        t.emit(0x4638, 0x0436, 0x0C36, 0x9606)
    elif kind == 'battle':
        # r0 est détruit par le trampoline : recalculer script + index.
        t.emit(0x19E8, 0x7880, 0x0200, 0x4308)  # r0=r5+r7; byte2<<8 | r1
    elif kind == 'summary':
        t.literal(3, 0x3028)
        t.emit(0x9307)  # reconstruire r7 utilisé par les champs suivants
        t.literal(3, 0x3200)
        t.emit(0x18CB, 0x781B, 0x2B00)
        t.branch(0xD100, 'egg')
        t.literal(3, 0x3290)
        t.emit(0x18C8, 0x210B, 0x2200)
        t.literal(3, ROM + address + len(t.code) + 9)
        t.emit(0x469E)  # LR Thumb explicite, retour via BX sur ARM7
        t.literal(3, 0x0803FBE9)  # GetMonData, chemin CFRU conservé
        t.emit(0x4718)
    # Dialogues : ID déjà dans r0. Aucun accès surnom.
    t.mark('lookup')
    t.literal(3, COUNT)
    t.emit(0x4298)  # cmp r0,r3
    t.branch(0xD300, 'valid')
    t.emit(0x2000)  # ID invalide => cellule 0, jamais lecture hors table
    t.mark('valid')
    t.emit(0x0080)
    t.literal(3, ROM + table)
    t.emit(0x5818)  # ldr r0,[r3,r0]
    if kind.startswith('dex'):
        t.emit(0x9002)  # pointeur dans r2 sauvegardé
        if kind == 'dex_r2':
            t.emit(0x9509)  # rejoue str r5,[ancien sp]
    elif kind == 'pc':
        t.emit(0x9001)
    elif kind.startswith('cfru_list'):
        t.emit(0x9003)
    elif kind.startswith('list'):
        t.emit(0x9000)
        if kind == 'list_store':
            t.emit(0x6010)
    elif kind.startswith('dialog'):
        t.emit(0x9001)
        t.emit(0x9200 if kind == 'dialog_r2' else 0x9400)
    elif kind == 'display_r7':
        t.emit(0x9006)
    elif kind == 'record_r5':
        t.emit(0x9004)
    elif kind == 'link_placeholders':
        t.mark('link_store')
        t.emit(0x4601, 0x4620)
        t.literal(3, ROM + address + len(t.code) + 9)
        t.emit(0x469E)
        t.literal(3, 0x0813CCAD)
        t.emit(0x4718)
    elif kind in ('copy_r0', 'copy_r4', 'copy_r5', 'copy_r10', 'copy_r0_unown',
                  'var1_r4', 'var2_r5', 'var2_r3', 'var2_record', 'stackcopy_r1',
                  'ptrdest_r3', 'ptrdest_r4', 'trade_first', 'trade_second', 'team_r4'):
        t.emit(0x9001)
        if kind in ('var1_r4', 'var2_r5', 'var2_r3', 'var2_record'):
            t.literal(3, 0x02021CD0 if kind == 'var1_r4' else 0x02021CF0)
            t.emit(0x9300)
        if kind == 'var2_r3':
            t.emit(0x230B, 0x9302)
        elif kind == 'stackcopy_r1':
            t.emit(0xAB0C, 0x9300)  # ancien sp+12 = sp+48
        elif kind.startswith('ptrdest'):
            t.emit(0x686B, 0x9300)
        elif kind == 'team_r4':
            t.emit(0x9600)
            t.literal(3, 0x08008DA5)
            t.emit(0x9303)
    elif kind == 'summary':
        # Saut inconditionnel court, même format de fixup que les conditions.
        t.branch(0xE000, 'summary_store')
        t.mark('egg')
        t.literal(3, 0x3028)
        t.emit(0x18C8)  # le nom d'œuf reste celui du buffer original
        t.mark('summary_store')
        t.emit(0x900B, 0x2002, 0x9001)  # pointeur ancien sp+8; r1=2
    elif kind == 'battle':
        # Seuls les buffers de dialogue connus ont une capacité >=20.
        for destination in (0x02021CD0, 0x02021CF0, 0x02021D04):
            t.literal(3, destination)
            t.emit(0x429E)  # cmp r6,r3
            t.branch(0xD000, 'copy')
        t.branch(0xE000, 'return')  # aucune écriture pour un buffer inconnu
        t.mark('copy')
        t.emit(0x4631, 0x220D)  # r1=dest,r2=13
        t.mark('copy_loop')
        t.emit(0x7803, 0x700B, 0x3001, 0x3101, 0x2BFF)
        t.branch(0xD000, 'return')
        t.emit(0x3A01)
        t.branch(0xD100, 'copy_loop')
    t.mark('return')
    t.emit(0x9B08, 0x469E)  # restaurer LR original
    t.literal(3, ROM + hook.end + 1)
    t.emit(0x9308, 0xBDFF)  # pop {r0-r7,pc}
    return t.finish()


def locate(data: bytes | bytearray) -> int | None:
    """Retrouve une réservation complète, authentifiée par son empreinte."""
    pos = data.find(MAGIC)
    if pos < 0:
        return None
    if pos % 4 or pos + SIZE > len(data) or data.find(MAGIC, pos + 1) >= 0:
        raise ValueError('Réservation espèces ambiguë')
    if data[pos+16:pos+48] != hashlib.sha256(data[pos+48:pos+SIZE]).digest():
        raise ValueError('Réservation espèces altérée')
    return pos


def pointer(data: bytes | bytearray, species_id: int) -> int:
    """Retourne l'offset du nom d'affichage pour un ID réel, formes incluses."""
    if not 0 <= species_id < COUNT:
        raise ValueError('ID espèce hors table')
    block = locate(data)
    if block is None:
        return BASE + species_id * STRIDE
    return struct.unpack_from('<I', data, block + TABLE + 4 * species_id)[0] - ROM


def guard_preimage(data: bytes | bytearray, offset: int, raw: bytes) -> bytes:
    """Projette les seuls hooks authentifiés sur un garde de code existant."""
    block = locate(data)
    expected = bytearray(raw)
    for i, hook in enumerate(HOOKS):
        original = bytes.fromhex(hook.preimage)
        start = max(offset, hook.address)
        end = min(offset + len(raw), hook.address + len(original))
        if start >= end:
            continue
        source_slice = slice(start - hook.address, end - hook.address)
        guard_slice = slice(start - offset, end - offset)
        if raw[guard_slice] != original[source_slice]:
            raise ValueError('Garde espèces différent de la préimage du hook')
        if block is not None:
            target = block + 0x40 + i * 0xC0
            code = stub(hook, target, block + TABLE)
            if data[target:target + len(code)] != code:
                raise ValueError('Trampoline espèces différent du code attendu')
            expected[guard_slice] = redirect(hook, target)[source_slice]
    return bytes(expected)


def apply(data: bytearray, encoded: dict[int, bytes]) -> dict[str, int]:
    """Installe atomiquement une réservation et les seuls lecteurs explicites."""
    existing = locate(data)
    for i, hook in enumerate(HOOKS):
        expected = bytes.fromhex(hook.preimage) if existing is None else redirect(hook, existing + 0x40 + i * 0xC0)
        if data[hook.address:hook.address + len(expected)] != expected:
            raise ValueError(f'Préimage de lecteur inattendue : 0x{hook.address:X}')
    for species_id, name in encoded.items():
        if not 0 <= species_id < COUNT or not 1 < len(name) <= CAPACITY or name[-1] != 0xFF or 0xFF in name[:-1]:
            raise ValueError('Nom/ID hors capacité de la table parallèle')
        if len(name) > STRIDE and species_id <= 0x1FF:
            raise ValueError('Nom long hors contrat : lecteurs EasyChat neuf bits non étendus')
    working = bytearray(data)
    block = existing
    if block is None:
        allocation = FreeSpaceAllocator(working).allocate(SIZE + 3)
        if allocation is None:
            raise ValueError('Espace réservé espèces insuffisant')
        block = (allocation + 3) & ~3
        working[block:block + SIZE] = bytes(SIZE)
        working[block:block + len(MAGIC)] = MAGIC
        for species_id in range(COUNT):
            struct.pack_into('<I', working, block + TABLE + 4 * species_id, ROM + BASE + species_id * STRIDE)
        for i, hook in enumerate(HOOKS):
            target = block + 0x40 + i * 0xC0
            code = stub(hook, target, block + TABLE)
            if len(code) > 0xC0 or target + len(code) > block + TABLE:
                raise ValueError('Trampoline hors réservation')
            working[target:target + len(code)] = code
            patch = redirect(hook, target)
            working[hook.address:hook.address + len(patch)] = patch
    for species_id, name in encoded.items():
        target = block + STRINGS + species_id * CAPACITY
        working[target:target + CAPACITY] = name + bytes(CAPACITY - len(name))
        struct.pack_into('<I', working, block + TABLE + 4 * species_id, ROM + target)
    working[block+16:block+48] = hashlib.sha256(working[block+48:block+SIZE]).digest()
    data[:] = working
    return {'names': len(encoded), 'reservation': block, 'size': SIZE, 'hooks': len(HOOKS)}
