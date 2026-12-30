# periodic-forge

A periodic table toolkit for the terminal — all 118 elements with English
and Indonesian names, electron configurations, a molar-mass calculator,
search/filter, an ASCII periodic table, element comparison and a seeded
quiz. Pure Python 3.12 standard library, no dependencies.

## Quick start

```bash
git clone <this-repo>
cd periodic-forge
python3 -m periodic_forge element Fe
python3 -m periodic_forge table
python3 -m periodic_forge molar 'Ca(OH)2'
```

## Usage

### Look up an element (symbol, English name, Indonesian name, or Z)

```console
$ python3 -m periodic_forge element Fe
Fe — Iron / Besi (Z=26)
  atomic weight      : 55.845
  group / period     : 8 / 4
  block / category   : d / transition metal
  phase at STP       : solid
  electronegativity  : 1.83 (Pauling)
  electron config    : [Ar] 3d6 4s2
  valence electrons  : 8 (estimate)
  oxidation states   : +2, +3 (common only)
```

`element emas`, `element Gold` and `element 79` all find gold. Add
`--json` for machine-readable output.

### Molar mass and composition

Formulas support nested parentheses and multipliers, e.g. `Al2(SO4)3`.
Unknown symbols and malformed formulas produce a clear error.

```console
$ python3 -m periodic_forge molar C6H12O6
C6H12O6: 180.156 g/mol (24 atoms)
  H   x12     12.096 g/mol    6.71%  (Hydrogen / Hidrogen)
  C   x6      72.066 g/mol   40.00%  (Carbon / Karbon)
  O   x6      95.994 g/mol   53.28%  (Oxygen / Oksigen)

$ python3 -m periodic_forge molar 'Ca(OH)2'
Ca(OH)2: 74.092 g/mol (5 atoms)
  H   x2       2.016 g/mol    2.72%  (Hydrogen / Hidrogen)
  O   x2      31.998 g/mol   43.19%  (Oxygen / Oksigen)
  Ca  x1      40.078 g/mol   54.09%  (Calcium / Kalsium)
```

(H2O comes out at 18.015 g/mol with the standard atomic weights used.)

### Electron configuration

Configurations are generated with the Madelung/Aufbau filling order, with
the well-known ground-state exceptions applied (Cr, Cu, Nb, Mo, Ru, Rh,
Pd, Ag, La, Ce, Gd, Pt, Au, Ac, Th, Pa, U, Np, Cm, Lr). Orbitals are
written in the conventional order (by shell n), so iron is
`[Ar] 3d6 4s2`.

```console
$ python3 -m periodic_forge config Cr
Cr (Z=24): [Ar] 3d5 4s1  [Aufbau exception]
valence electrons (estimate): 6
```

### Search and filter

```console
$ python3 -m periodic_forge search --category "noble gas"
  2  He  Helium         Helium         noble gas                gas
 10  Ne  Neon           Neon           noble gas                gas
 18  Ar  Argon          Argon          noble gas                gas
 36  Kr  Krypton        Kripton        noble gas                gas
 54  Xe  Xenon          Xenon          noble gas                gas
 86  Rn  Radon          Radon          noble gas                gas
6 element(s)
```

Filters: free text (symbol or EN/ID name substring), `--group`,
`--period`, `--block` (s/p/d/f), `--category`, `--phase`, plus `--json`.

### ASCII periodic table

```console
$ python3 -m periodic_forge table
     1   2   3   4   5   6   7   8   9   10  11  12  13  14  15  16  17  18
1    H                                                                   He
2    Li  Be                                          B   C   N   O   F   Ne
3    Na  Mg                                          Al  Si  P   S   Cl  Ar
4    K   Ca  Sc  Ti  V   Cr  Mn  Fe  Co  Ni  Cu  Zn  Ga  Ge  As  Se  Br  Kr
5    Rb  Sr  Y   Zr  Nb  Mo  Tc  Ru  Rh  Pd  Ag  Cd  In  Sn  Sb  Te  I   Xe
6    Cs  Ba La*  Hf  Ta  W   Re  Os  Ir  Pt  Au  Hg  Tl  Pb  Bi  Po  At  Rn
7    Fr  Ra Ac*  Rf  Db  Sg  Bh  Hs  Mt  Ds  Rg  Cn  Nh  Fl  Mc  Lv  Ts  Og

La*          La  Ce  Pr  Nd  Pm  Sm  Eu  Gd  Tb  Dy  Ho  Er  Tm  Yb  Lu
Ac*          Ac  Th  Pa  U   Np  Pu  Am  Cm  Bk  Cf  Es  Fm  Md  No  Lr
```

### Compare and quiz

```bash
python3 -m periodic_forge compare Fe Au          # side-by-side + notes
python3 -m periodic_forge quiz --seed 42 --count 5   # answers from stdin
python3 -m periodic_forge stats                  # dataset statistics
```

The quiz is seeded, so the same `--seed` always gives the same questions
(symbol→name, name→symbol, atomic number). English and Indonesian names
are both accepted. Example (answers typed on stdin):

```console
$ printf 'Timbal\n15\n' | python3 -m periodic_forge quiz --seed 42 --count 2
Q1. What is the name of the element with symbol Pb?
Q2. What is the atomic number of P (Phosphorus)?
OK  What is the name of the element with symbol Pb? -> Timbal
OK  What is the atomic number of P (Phosphorus)? -> 15
Score: 2/2 (100.0%)
```

## Library use

```python
from periodic_forge import get_element, molar_mass, electron_configuration

get_element("emas").symbol            # 'Au'
molar_mass("Al2(SO4)3")               # 342.132
electron_configuration("Cu")          # '[Ar] 3d10 4s1'
```

## Data sources, conventions and limitations

- **Atomic weights**: CIAAW conventional standard atomic weights, abridged
  as commonly tabulated (H 1.008, Fe 55.845, Au 196.97, ...). Elements
  without a standard atomic weight (Tc, Pm, and the synthetic/heavy
  elements, plus trace elements such as Po, At, Rn, Fr, Ra) carry the
  bracketed mass number of a well-known long-lived isotope instead;
  synthetic elements are flagged in the data. Those numbers are *not*
  standard atomic weights.
- **Electronegativity**: Pauling scale, only where a value is commonly
  tabulated (85 of 118 elements). Noble gases and most synthetic
  elements are `None` — never invented.
- **Group convention**: lanthanides (57–71) and actinides (89–103) have
  `group=None` and are drawn as f-block rows under `La*`/`Ac*`
  placeholders; Sc and Y are the group-3 members in the main body. (The
  La/Ac vs Lu/Lr group-3 question is a display convention, not settled
  science.) Helium is s-block, displayed in group 18.
- **Categories**: alkali metal, alkaline earth metal, transition metal,
  post-transition metal, metalloid, reactive nonmetal, halogen, noble
  gas, lanthanide, actinide, and `unknown` for Z ≥ 104 (properties
  predicted, not established). Borderline calls (e.g. Po as
  post-transition metal, At as halogen) follow common textbook tables.
- **Phase at STP** is approximate: only Br and Hg are liquid; Z ≥ 104 is
  `unknown`.
- **Electron configurations** are generated by the Madelung rule plus the
  documented exceptions listed above; for Z ≥ 104 they are predictions.
- **Valence electrons** are an estimate: outer-shell electrons for s/p
  block, ns + (n−1)d for d/f block (f electrons treated as core-like).
  For transition metals this is a group-like count, not a bonding claim.
- **Oxidation states** list only common, well-established states
  (main group + familiar transition metals such as Fe +2/+3, Cu +1/+2,
  Zn +2, Ag +1). An empty list means "not listed here", not "none exist".
- **Formula parser** intentionally rejects charges, hydrates
  (`CuSO4.5H2O`), brackets and isotope labels with a clear error rather
  than guessing.

## Tests

```bash
python3 -m unittest discover -s tests -v   # 71 tests
```

Dataset integrity (118 elements, Z 1–118, unique symbols), known values
(Fe 55.845, Emas, liquid Br/Hg, noble gases), configuration exceptions
(Cr, Cu, Pd, Au, U...), molar masses (H2O 18.015, Ca(OH)2 74.092,
glucose 180.156), parser errors, Indonesian-name search, table rendering,
seeded-quiz determinism/scoring and CLI smoke tests.

## License

MIT — see [LICENSE](LICENSE).
