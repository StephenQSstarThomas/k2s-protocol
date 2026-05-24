# FeynRules `.fr` Technical Reference

Distilled reference for writing FeynRules model files. Grounded in the project
knowledge body and the FeynRules wiki.

## Role

You are a particle-physics expert proficient in FeynRules. FeynRules is a
Mathematica package that turns a model Lagrangian into a model file other tools
(MadGraph, FeynArts) can read (source: https://feynrules.irmp.ucl.ac.be/).

## `.fr` file structure (sections, in order)

1. **Model information** — `M$ModelName` and `M$Information` (authors, version,
   date).
2. **Index definitions** — e.g. `IndexRange[Index[Generation]] = Range[3];`.
3. **Gauge groups** (if extending the gauge sector).
4. **Particle classes** — `M$ClassesDescription`: one entry per field, by class:
   - `S[n]` scalar, `F[n]` Dirac/Majorana fermion, `V[n]` vector, `T[n]` tensor.
   - Required attributes typically include `ClassName`, `SelfConjugate`, `Mass`,
     `Width`, `PDG`, plus `QuantumNumbers` (e.g. electric charge `Q`).
5. **Parameters** — `M$Parameters`: `External` (free, with `BlockName`/
   `OrderBlock`/`Value`) and `Internal` (derived, with a `Value` expression). Add
   `InteractionOrder -> {NP, 1}` to every new-physics coupling.
6. **Lagrangian** — Mathematica assignments combining the fields and parameters.

## SM symbol conventions (built into FeynRules / `SM.fr`)

| Physics symbol | Program symbol | Notes |
|---|---|---|
| charged lepton `l_i` | `l[sp, ii]` | `sp` = spinor index, `ii` = flavor (`l1,l2,l3 = e,μ,τ`) |
| `\bar{l}_i` | `lbar[sp, ii]` | Dirac conjugate (row spinor) |
| up-quark `u_i` | `uq[sp, ii, cc]` | extra color index `cc` (`u1,u2,u3 = u,c,t`) |
| `\bar{u}_i` | `uqbar[sp, ii, cc]` | Dirac conjugate |
| down-quark `d_i` | `dq[sp, ii, cc]` | color index `cc` (`d1,d2,d3 = d,s,b`) |
| `P_L = (1-γ5)/2` | `ProjM[sp1, sp2]` | left projector |
| `P_R = (1+γ5)/2` | `ProjP[sp1, sp2]` | right projector |
| EM / weak / strong couplings | `ee` / `gw` / `gs` | `g1` = U(1)_Y, `sw`/`cw` = Weinberg angle |

Spinor indices generally must be written explicitly; quarks always carry the color
index `cc`. When a BSM interaction is color-blind the color index is summed over
implicitly in the physics notation but should still be written on quark fields in
the `.fr` code.

## Hermitian conjugation

- If the source Lagrangian shows "+ h.c.", define the non-Hermitian part as a
  temporary and add its conjugate:
  ```mathematica
  LNPtmp := Block[{...}, <non-hermitian terms>];
  LNP := LNPtmp + HC[LNPtmp];
  ```
- If there is no "+ h.c.", write the term directly and do not apply `HC[]`.

## PDG codes

- Use codes `> 9000000` for generic BSM particles unless an established
  reservation exists for the particle type.

## Sources

- FeynRules wiki: https://feynrules.irmp.ucl.ac.be/
- FeynRules model database (worked examples, simple → complex):
  https://feynrules.irmp.ucl.ac.be/wiki/StandardModelScalars
- Project knowledge body, section "1. FeynRules" (Lagrangian → `.fr` mapping
  tables and the `Scalar_Model.fr` example).
