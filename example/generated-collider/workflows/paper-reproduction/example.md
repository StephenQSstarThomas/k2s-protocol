# Paper Reproduction — Example (KK graviton dilepton cross section)

# 1. Target

Considering the KK graviton model, plot the cross section of the process
`e+ e- > mu+ mu-` as a function of the center-of-mass energy √s.

# 2. Model

## 2.1 Lagrangian

$$ \mathcal{L}_{\mathrm{int}} = -\frac{1}{\overline{M}_{Pl}} T^{\alpha\beta} h^{(0)}_{\alpha\beta} -\frac{1}{\Lambda_\pi} T^{\alpha\beta} \sum_{n=1}^{5} h^{(n)}_{\alpha\beta} $$

- `T^{αβ}`: total symmetric energy–momentum tensor of the SM fields
- `h^{(0)}`: massless 4D graviton (zero mode), coupling `1/M_Pl`
- `h^{(n)}`: massive KK gravitons `n = 1..5`, mass `m_n`, coupling `1/Λ_π`

## 2.2 Parameters

- Free parameters: graviton masses `m_n`, `M_Pl`, `Λ_π`
- Fixed parameters: `m_1 = 600`, `m_2 = 1098`, `m_3 = 1592`, `m_4 = 2086`,
  `m_5 = 2580` GeV; `M_Pl = 2.4e18` GeV; `Λ_π = 522` GeV

# 3. Collider Process

## 3.1 Process

$$ e^+ e^- \to \mu^+ \mu^- $$

## 3.2 Simulation settings

- Beam energies equal: `E+ = E- = √s/2`
- 100 events per energy point
- Graviton widths computed automatically (two-body decays only)

## 3.3 Runs

One run per energy point:

- √s = 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200 GeV

# 4. Analysis

**step 1**: read the cross section `σ(e+ e- > mu+ mu-)` from the simulation output
for each energy point.
**step 2**: collect the (√s, σ) pairs.
**step 3**: plot σ versus √s.

# 5. Output

- x-axis: √s (GeV), range [50, 1500], linear scale
- y-axis: σ (fb), range [400, 5e6], logarithmic scale
- style: single blue line

> Acceptance: the curve matches the published figure and conforms to this spec.
